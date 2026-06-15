from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q, Avg
from django.http import JsonResponse
from django.utils import timezone
from datetime import date
from .models import Job, Application, Category, SavedJob
from .forms import JobForm, ApplicationForm, ApplicationStatusForm
from accounts.models import CandidateProfile, RecruiterProfile


def home(request):
    featured_jobs = Job.objects.filter(is_active=True)[:6]
    categories = Category.objects.all()
    total_jobs = Job.objects.filter(is_active=True).count()
    total_companies = Job.objects.values('company_name').distinct().count()
    total_candidates = 0
    try:
        from accounts.models import User
        total_candidates = User.objects.filter(role='candidate').count()
    except Exception:
        pass
    context = {
        'featured_jobs': featured_jobs,
        'categories': categories,
        'total_jobs': total_jobs,
        'total_companies': total_companies,
        'total_candidates': total_candidates,
    }
    return render(request, 'home/index.html', context)


def dashboard_redirect(request):
    if not request.user.is_authenticated:
        return redirect('login')
    if request.user.is_recruiter():
        return redirect('recruiter_dashboard')
    return redirect('candidate_dashboard')


def _get_skill_match(user, job):
    """Calculate skill match percentage between candidate profile and job."""
    try:
        profile = user.candidate_profile
        candidate_skills = set(s.strip().lower() for s in profile.skills.split(',') if s.strip())
        job_skills = set(s.strip().lower() for s in job.skills_required.split(',') if s.strip())
        if not job_skills:
            return 0
        matched = candidate_skills & job_skills
        return round(len(matched) / len(job_skills) * 100)
    except Exception:
        return 0


def _get_days_remaining(deadline):
    """Get days remaining until deadline."""
    today = date.today()
    diff = (deadline - today).days
    return diff


def job_list(request):
    jobs = Job.objects.filter(is_active=True)
    query = request.GET.get('q', '')
    location = request.GET.get('location', '')
    job_type = request.GET.get('job_type', '')
    category = request.GET.get('category', '')
    experience = request.GET.get('experience', '')
    salary_min = request.GET.get('salary_min', '')

    if query:
        jobs = jobs.filter(Q(title__icontains=query) | Q(company_name__icontains=query) | Q(skills_required__icontains=query))
    if location:
        jobs = jobs.filter(location__icontains=location)
    if job_type:
        jobs = jobs.filter(job_type=job_type)
    if category:
        jobs = jobs.filter(category__id=category)
    if experience:
        jobs = jobs.filter(experience=experience)
    if salary_min:
        try:
            jobs = jobs.filter(salary_min__gte=int(salary_min))
        except Exception:
            pass

    categories = Category.objects.all()
    saved_job_ids = []
    applied_job_ids = []
    if request.user.is_authenticated:
        saved_job_ids = list(SavedJob.objects.filter(user=request.user).values_list('job_id', flat=True))
        if request.user.is_candidate():
            applied_job_ids = list(Application.objects.filter(applicant=request.user).values_list('job_id', flat=True))

    # Attach skill match + days remaining
    jobs_list = list(jobs)
    for job in jobs_list:
        job.days_remaining = _get_days_remaining(job.deadline)
        if request.user.is_authenticated and request.user.is_candidate():
            job.skill_match = _get_skill_match(request.user, job)
        else:
            job.skill_match = None

    context = {
        'jobs': jobs_list,
        'categories': categories,
        'saved_job_ids': saved_job_ids,
        'applied_job_ids': applied_job_ids,
        'query': query,
        'location': location,
        'selected_type': job_type,
        'selected_category': category,
        'selected_experience': experience,
        'selected_salary': salary_min,
        'job_types': Job.JOB_TYPE_CHOICES,
        'experience_choices': Job.EXPERIENCE_CHOICES,
        'total_results': len(jobs_list),
    }
    return render(request, 'jobs/job_list.html', context)


def ajax_job_search(request):
    """AJAX endpoint for live job search."""
    query = request.GET.get('q', '').strip()
    jobs = Job.objects.filter(is_active=True)
    if query:
        jobs = jobs.filter(
            Q(title__icontains=query) |
            Q(company_name__icontains=query) |
            Q(skills_required__icontains=query) |
            Q(location__icontains=query)
        )[:8]
    results = []
    for job in jobs:
        results.append({
            'id': job.pk,
            'title': job.title,
            'company': job.company_name,
            'location': job.location,
            'type': job.get_job_type_display(),
            'salary': job.get_salary_display(),
            'url': f'/jobs/{job.pk}/',
        })
    return JsonResponse({'results': results, 'count': len(results)})


def job_detail(request, pk):
    job = get_object_or_404(Job, pk=pk, is_active=True)
    has_applied = False
    application = None
    is_saved = False
    skill_match = None

    if request.user.is_authenticated and request.user.is_candidate():
        has_applied = Application.objects.filter(job=job, applicant=request.user).exists()
        if has_applied:
            application = Application.objects.get(job=job, applicant=request.user)
        is_saved = SavedJob.objects.filter(user=request.user, job=job).exists()
        skill_match = _get_skill_match(request.user, job)

    similar_jobs = Job.objects.filter(is_active=True, category=job.category).exclude(pk=pk)[:3]
    days_remaining = _get_days_remaining(job.deadline)

    avg_min = Job.objects.filter(category=job.category, salary_min__gt=0).aggregate(Avg('salary_min'))['salary_min__avg'] or 0
    avg_max = Job.objects.filter(category=job.category, salary_max__gt=0).aggregate(Avg('salary_max'))['salary_max__avg'] or 0
    category_avg_salary = (avg_min + avg_max) / 2 if avg_max else avg_min

    collections = []
    if request.user.is_authenticated and request.user.is_candidate():
        collections = JobCollection.objects.filter(user=request.user)

    context = {
        'job': job,
        'has_applied': has_applied,
        'application': application,
        'is_saved': is_saved,
        'similar_jobs': similar_jobs,
        'skill_match': skill_match,
        'days_remaining': days_remaining,
        'category_avg_salary': category_avg_salary,
        'collections': collections,
    }
    return render(request, 'jobs/job_detail.html', context)


@login_required
def apply_job(request, pk):
    if not request.user.is_candidate():
        messages.error(request, 'Only candidates can apply for jobs.')
        return redirect('job_detail', pk=pk)

    job = get_object_or_404(Job, pk=pk, is_active=True)

    if Application.objects.filter(job=job, applicant=request.user).exists():
        messages.warning(request, 'You have already applied for this job.')
        return redirect('job_detail', pk=pk)

    if request.method == 'POST':
        form = ApplicationForm(request.POST, request.FILES)
        if form.is_valid():
            app = form.save(commit=False)
            app.job = job
            app.applicant = request.user
            if not app.resume:
                try:
                    profile = request.user.candidate_profile
                    if profile.resume:
                        app.resume = profile.resume
                except Exception:
                    pass
                    
            # Handle Custom Questions
            if job.custom_questions:
                answers = []
                for idx, q in enumerate(job.custom_questions):
                    ans = request.POST.get(f'custom_question_{idx}', '').strip()
                    answers.append({'question': q, 'answer': ans})
                app.custom_answers = answers
                
            app.save()
            messages.success(request, f'Application submitted for "{job.title}"! 🎉')
            return redirect('my_applications')
    else:
        form = ApplicationForm()

    return render(request, 'jobs/apply.html', {'form': form, 'job': job})


@login_required
def quick_apply(request, pk):
    """AJAX quick apply from listing page."""
    if not request.user.is_candidate():
        return JsonResponse({'success': False, 'error': 'Only candidates can apply.'})

    job = get_object_or_404(Job, pk=pk, is_active=True)

    if Application.objects.filter(job=job, applicant=request.user).exists():
        return JsonResponse({'success': False, 'error': 'Already applied!'})

    if request.method == 'POST':
        cover_letter = request.POST.get('cover_letter', '').strip()
        if len(cover_letter) < 20:
            return JsonResponse({'success': False, 'error': 'Cover letter too short (min 20 chars).'})

        app = Application(job=job, applicant=request.user, cover_letter=cover_letter)
        try:
            profile = request.user.candidate_profile
            resume = profile.resume
        except Exception:
            resume = None

        if not resume:
            return JsonResponse({'success': False, 'error': 'You must upload a resume to your profile first.'})

        # Process custom questions if passed via AJAX
        answers = []
        if job.custom_questions:
            for idx, q in enumerate(job.custom_questions):
                ans = request.POST.get(f'custom_question_{idx}', '').strip()
                answers.append({'question': q, 'answer': ans})

        Application.objects.create(
            job=job,
            applicant=request.user,
            cover_letter=cover_letter,
            resume=resume,
            custom_answers=answers
        )
        return JsonResponse({'success': True, 'message': 'Application submitted successfully! 🎉'})

    return JsonResponse({'success': False, 'error': 'Invalid request.'})


@login_required
def save_job(request, pk):
    job = get_object_or_404(Job, pk=pk)
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        saved, created = SavedJob.objects.get_or_create(user=request.user, job=job)
        if not created:
            saved.delete()
            return JsonResponse({'saved': False, 'message': 'Job removed from saved list.'})
        return JsonResponse({'saved': True, 'message': 'Job saved! 🔖'})

    saved, created = SavedJob.objects.get_or_create(user=request.user, job=job)
    if not created:
        saved.delete()
        messages.info(request, 'Job removed from saved list.')
    else:
        messages.success(request, 'Job saved successfully!')
    return redirect(request.META.get('HTTP_REFERER', 'job_list'))


# ─── Candidate Dashboard ─────────────────────────────────────────────────────

def _calc_profile_completion(user, profile):
    """Calculate profile completion percentage."""
    fields = [
        bool(user.first_name),
        bool(user.last_name),
        bool(user.email),
        bool(user.phone),
        bool(user.profile_pic),
        bool(profile and profile.skills),
        bool(profile and profile.education),
        bool(profile and profile.experience),
        bool(profile and profile.location),
        bool(profile and profile.resume),
    ]
    return round(sum(fields) / len(fields) * 100)


def _get_recommended_jobs(user):
    try:
        profile = user.candidate_profile
        candidate_skills = set(s.strip().lower() for s in profile.skills.split(',') if s.strip())
        if not candidate_skills:
            return Job.objects.filter(is_active=True)[:5]
        
        jobs = Job.objects.filter(is_active=True)
        scored = []
        for job in jobs:
            job_skills = set(s.strip().lower() for s in job.skills_required.split(',') if s.strip())
            match = len(candidate_skills & job_skills) / len(job_skills) if job_skills else 0
            scored.append((match, job))
        scored.sort(key=lambda x: x[0], reverse=True)
        return [j for m, j in scored[:5]]
    except Exception:
        return Job.objects.filter(is_active=True)[:5]


def _predict_expected_salary(profile):
    if not profile or not profile.skills:
        return 0
    skills_count = len([s for s in profile.skills.split(',') if s.strip()])
    base = 300000  # Base 3 LPA
    exp_modifier = 0
    if '1-2' in profile.experience: exp_modifier = 200000
    elif '3-5' in profile.experience: exp_modifier = 500000
    elif '5-8' in profile.experience: exp_modifier = 1000000
    elif '8+' in profile.experience: exp_modifier = 2000000
    
    return base + exp_modifier + (skills_count * 50000)


@login_required
def candidate_dashboard(request):
    if not request.user.is_candidate():
        return redirect('recruiter_dashboard')
    applications = Application.objects.filter(applicant=request.user).select_related('job')
    saved_jobs = SavedJob.objects.filter(user=request.user).select_related('job')
    
    profile = None
    try:
        profile = request.user.candidate_profile
    except Exception:
        pass

    recommended_jobs = _get_recommended_jobs(request.user)
    profile_completion = _calc_profile_completion(request.user, profile)
    expected_salary = _predict_expected_salary(profile)

    stats = {
        'total_applied': applications.count(),
        'pending': applications.filter(status='pending').count(),
        'shortlisted': applications.filter(status='shortlisted').count(),
        'accepted': applications.filter(status='accepted').count(),
        'rejected': applications.filter(status='rejected').count(),
        'saved': saved_jobs.count(),
    }
    import json
    heatmap_data = {}
    for app in applications:
        d_str = app.applied_at.strftime('%Y-%m-%d')
        heatmap_data[d_str] = heatmap_data.get(d_str, 0) + 1

    context = {
        'applications': applications[:5],
        'saved_jobs': saved_jobs[:4],
        'recommended_jobs': recommended_jobs,
        'stats': stats,
        'profile': profile,
        'profile_completion': profile_completion,
        'expected_salary': expected_salary,
        'heatmap_data': json.dumps(heatmap_data),
    }
    return render(request, 'dashboard/candidate.html', context)


@login_required
def my_applications(request):
    if not request.user.is_candidate():
        return redirect('dashboard')
    status_filter = request.GET.get('status', '')
    applications = Application.objects.filter(applicant=request.user).select_related('job')
    if status_filter:
        applications = applications.filter(status=status_filter)
    context = {
        'applications': applications,
        'status_filter': status_filter,
        'status_choices': Application.STATUS_CHOICES,
    }
    return render(request, 'jobs/my_applications.html', context)


# ─── Recruiter Dashboard ─────────────────────────────────────────────────────

@login_required
def recruiter_dashboard(request):
    if not request.user.is_recruiter():
        return redirect('candidate_dashboard')
    jobs = Job.objects.filter(posted_by=request.user)
    all_applications = Application.objects.filter(job__posted_by=request.user).select_related('job', 'applicant')
    profile = None
    try:
        profile = request.user.recruiter_profile
    except Exception:
        pass

    stats = {
        'total_jobs': jobs.count(),
        'active_jobs': jobs.filter(is_active=True).count(),
        'total_applications': all_applications.count(),
        'pending': all_applications.filter(status='pending').count(),
        'shortlisted': all_applications.filter(status='shortlisted').count(),
        'accepted': all_applications.filter(status='accepted').count(),
    }
    context = {
        'jobs': jobs[:5],
        'recent_applications': all_applications[:5],
        'stats': stats,
        'profile': profile,
    }
    return render(request, 'dashboard/recruiter.html', context)


@login_required
def post_job(request):
    if not request.user.is_recruiter():
        messages.error(request, 'Only recruiters can post jobs.')
        return redirect('home')
    if request.method == 'POST':
        form = JobForm(request.POST, request.FILES)
        if form.is_valid():
            job = form.save(commit=False)
            job.posted_by = request.user
            try:
                profile = request.user.recruiter_profile
                if not job.company_name:
                    job.company_name = profile.company_name
            except Exception:
                pass
            job.save()
            messages.success(request, f'Job "{job.title}" posted successfully! 🚀')
            return redirect('manage_jobs')
    else:
        form = JobForm()
        try:
            form.fields['company_name'].initial = request.user.recruiter_profile.company_name
        except Exception:
            pass
    return render(request, 'jobs/post_job.html', {'form': form})


@login_required
def edit_job(request, pk):
    job = get_object_or_404(Job, pk=pk, posted_by=request.user)
    if request.method == 'POST':
        form = JobForm(request.POST, request.FILES, instance=job)
        if form.is_valid():
            form.save()
            messages.success(request, 'Job updated successfully!')
            return redirect('manage_jobs')
    else:
        form = JobForm(instance=job)
    return render(request, 'jobs/post_job.html', {'form': form, 'edit': True, 'job': job})


@login_required
def delete_job(request, pk):
    job = get_object_or_404(Job, pk=pk, posted_by=request.user)
    if request.method == 'POST':
        job.delete()
        messages.success(request, 'Job deleted successfully.')
        return redirect('manage_jobs')
    return render(request, 'jobs/confirm_delete.html', {'job': job})


@login_required
def manage_jobs(request):
    if not request.user.is_recruiter():
        return redirect('dashboard')
    jobs = Job.objects.filter(posted_by=request.user).order_by('-created_at')
    return render(request, 'jobs/manage_jobs.html', {'jobs': jobs})


@login_required
def job_applications(request, pk):
    job = get_object_or_404(Job, pk=pk, posted_by=request.user)
    status_filter = request.GET.get('status', '')
    applications = Application.objects.filter(job=job).select_related('applicant')
    if status_filter:
        applications = applications.filter(status=status_filter)
    stats = {
        'total': Application.objects.filter(job=job).count(),
        'pending': Application.objects.filter(job=job, status='pending').count(),
        'shortlisted': Application.objects.filter(job=job, status='shortlisted').count(),
        'accepted': Application.objects.filter(job=job, status='accepted').count(),
        'rejected': Application.objects.filter(job=job, status='rejected').count(),
    }
    return render(request, 'jobs/job_applications.html', {
        'job': job,
        'applications': applications,
        'stats': stats,
        'status_filter': status_filter,
        'status_choices': Application.STATUS_CHOICES,
    })


from .forms import JobForm, ApplicationForm, ApplicationStatusForm, InterviewForm

@login_required
def update_application(request, pk):
    application = get_object_or_404(Application, pk=pk, job__posted_by=request.user)
    interview = getattr(application, 'interview', None)
    
    if request.method == 'POST':
        form = ApplicationStatusForm(request.POST, instance=application)
        interview_form = InterviewForm(request.POST, instance=interview)
        
        if form.is_valid():
            app_instance = form.save()
            if app_instance.status in ['shortlisted', 'accepted'] and interview_form.is_valid() and interview_form.cleaned_data.get('scheduled_time'):
                i_instance = interview_form.save(commit=False)
                i_instance.application = app_instance
                i_instance.save()
            
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({'success': True, 'status': application.get_status_display()})
            messages.success(request, f'Status updated to {application.get_status_display()}.')
            return redirect('job_applications', pk=application.job.pk)
    else:
        form = ApplicationStatusForm(instance=application)
        interview_form = InterviewForm(instance=interview)
        
    return render(request, 'jobs/update_application.html', {
        'form': form, 
        'interview_form': interview_form,
        'application': application
    })


@login_required
def toggle_job_status(request, pk):
    job = get_object_or_404(Job, pk=pk, posted_by=request.user)
    job.is_active = not job.is_active
    job.save()
    status = 'activated' if job.is_active else 'deactivated'
    messages.success(request, f'Job "{job.title}" has been {status}.')
    return redirect('manage_jobs')

import csv
from django.http import HttpResponse

@login_required
def export_applications_csv(request, pk):
    if not request.user.is_recruiter():
        return redirect('dashboard')
    job = get_object_or_404(Job, pk=pk, posted_by=request.user)
    
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = f'attachment; filename="applications_{job.pk}.csv"'
    
    writer = csv.writer(response)
    writer.writerow(['Applicant Name', 'Email', 'Phone', 'Location', 'Status', 'Applied Date'])
    
    applications = Application.objects.filter(job=job).select_related('applicant', 'applicant__candidate_profile')
    for app in applications:
        profile = getattr(app.applicant, 'candidate_profile', None)
        phone = app.applicant.phone
        location = profile.location if profile else ''
        writer.writerow([
            app.applicant.get_full_name() or app.applicant.username,
            app.applicant.email,
            phone,
            location,
            app.get_status_display(),
            app.applied_at.strftime('%Y-%m-%d')
        ])
    return response

import json

@login_required
def bulk_update_applications(request, pk):
    if not request.user.is_recruiter():
        return JsonResponse({'success': False, 'error': 'Unauthorized'})
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            app_ids = data.get('application_ids', [])
            new_status = data.get('status', '')
            if app_ids and new_status in dict(Application.STATUS_CHOICES):
                Application.objects.filter(id__in=app_ids, job__posted_by=request.user).update(status=new_status)
                return JsonResponse({'success': True})
        except Exception as e:
            return JsonResponse({'success': False, 'error': str(e)})
    return JsonResponse({'success': False, 'error': 'Invalid request'})


from accounts.models import CandidateProfile

@login_required
def suggested_candidates(request):
    if not request.user.is_recruiter():
        return redirect('dashboard')
    
    # Simple talent search based on search query
    query = request.GET.get('q', '').strip()
    candidates = CandidateProfile.objects.filter(visibility='public')
    
    if query:
        candidates = candidates.filter(
            Q(skills__icontains=query) | 
            Q(user__first_name__icontains=query) |
            Q(user__last_name__icontains=query) |
            Q(experience__icontains=query)
        )
    
    # Try to match with recruiter's active jobs
    jobs = Job.objects.filter(posted_by=request.user, is_active=True)
    job_skills = set()
    for j in jobs:
        if j.skills_required:
            for s in j.skills_required.split(','):
                if s.strip():
                    job_skills.add(s.strip().lower())
    
    scored_candidates = []
    for c in candidates:
        c_skills = set(s.strip().lower() for s in c.skills.split(',') if s.strip())
        match = len(c_skills & job_skills)
        scored_candidates.append((match, c))
        
    # Sort by match score
    scored_candidates.sort(key=lambda x: x[0], reverse=True)
    sorted_candidates = [c for m, c in scored_candidates]
    
    return render(request, 'jobs/suggested_candidates.html', {
        'candidates': sorted_candidates[:20],
        'query': query
    })

from .models import JobAlert, Interview, CompanyReview

@login_required
def my_interviews(request):
    if not request.user.is_candidate():
        return redirect('dashboard')
    # Get interviews for this candidate
    interviews = Interview.objects.filter(application__applicant=request.user).order_by('scheduled_time')
    return render(request, 'jobs/my_interviews.html', {'interviews': interviews})


@login_required
def job_alerts(request):
    if not request.user.is_candidate():
        return redirect('dashboard')
    
    if request.method == 'POST':
        keywords = request.POST.get('keywords', '')
        location = request.POST.get('location', '')
        if keywords or location:
            JobAlert.objects.create(user=request.user, keywords=keywords, location=location)
            messages.success(request, 'Job alert created!')
        return redirect('job_alerts')
        
    alerts = JobAlert.objects.filter(user=request.user)
    return render(request, 'jobs/job_alerts.html', {'alerts': alerts})

@login_required
def delete_job_alert(request, pk):
    alert = get_object_or_404(JobAlert, pk=pk, user=request.user)
    alert.delete()
    messages.success(request, 'Job alert deleted.')
    return redirect('job_alerts')

@login_required
def company_reviews(request):
    reviews = CompanyReview.objects.all().order_by('-created_at')
    if request.method == 'POST' and request.user.is_candidate():
        company_name = request.POST.get('company_name', '')
        rating = request.POST.get('rating', '5')
        review_text = request.POST.get('review_text', '')
        if company_name and review_text:
            CompanyReview.objects.create(
                candidate=request.user,
                company_name=company_name,
                rating=int(rating),
                review_text=review_text
            )
            messages.success(request, 'Review submitted successfully!')
            return redirect('company_reviews')
    
    return render(request, 'jobs/company_reviews.html', {'reviews': reviews})

from .models import Notification, JobCollection

@login_required
def notifications(request):
    notifs = Notification.objects.filter(user=request.user).order_by('-created_at')
    if request.method == 'POST':
        notifs.update(is_read=True)
        return JsonResponse({'success': True})
    return render(request, 'jobs/notifications.html', {'notifications': notifs})

@login_required
def job_collections(request):
    if not request.user.is_candidate():
        return redirect('dashboard')
    
    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        if name:
            JobCollection.objects.create(user=request.user, name=name)
            messages.success(request, f'Collection "{name}" created.')
        return redirect('job_collections')
        
    collections = JobCollection.objects.filter(user=request.user).prefetch_related('jobs')
    return render(request, 'jobs/job_collections.html', {'collections': collections})

@login_required
def add_to_collection(request, job_id):
    if not request.user.is_candidate() or request.method != 'POST':
        return redirect('dashboard')
    
    collection_id = request.POST.get('collection_id')
    job = get_object_or_404(Job, pk=job_id)
    collection = get_object_or_404(JobCollection, pk=collection_id, user=request.user)
    
    collection.jobs.add(job)
    messages.success(request, f'Added {job.title} to {collection.name}.')
    return redirect('job_detail', pk=job.pk)
