from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import RegisterForm, LoginForm, CandidateProfileForm, RecruiterProfileForm, UserUpdateForm
from .models import CandidateProfile, RecruiterProfile


def register_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            # Create profile based on role
            if user.role == 'candidate':
                CandidateProfile.objects.create(user=user)
            else:
                RecruiterProfile.objects.create(user=user, company_name='My Company')
            login(request, user)
            messages.success(request, f'Welcome, {user.first_name}! Your account has been created.')
            return redirect('setup_profile')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = RegisterForm()
    return render(request, 'accounts/register.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f'Welcome back, {user.first_name or user.username}!')
            next_url = request.GET.get('next', 'dashboard')
            return redirect(next_url)
        else:
            messages.error(request, 'Invalid username or password.')
    else:
        form = LoginForm()
    return render(request, 'accounts/login.html', {'form': form})


def logout_view(request):
    logout(request)
    messages.info(request, 'You have been logged out successfully.')
    return redirect('home')


@login_required
def setup_profile(request):
    user = request.user
    if user.is_candidate():
        profile, _ = CandidateProfile.objects.get_or_create(user=user)
        if request.method == 'POST':
            form = CandidateProfileForm(request.POST, request.FILES, instance=profile)
            user_form = UserUpdateForm(request.POST, request.FILES, instance=user)
            if form.is_valid() and user_form.is_valid():
                user_form.save()
                form.save()
                messages.success(request, 'Profile updated successfully!')
                return redirect('candidate_dashboard')
        else:
            form = CandidateProfileForm(instance=profile)
            user_form = UserUpdateForm(instance=user)
        return render(request, 'accounts/setup_candidate.html', {'form': form, 'user_form': user_form})
    else:
        profile, _ = RecruiterProfile.objects.get_or_create(user=user, defaults={'company_name': 'My Company'})
        if request.method == 'POST':
            form = RecruiterProfileForm(request.POST, request.FILES, instance=profile)
            user_form = UserUpdateForm(request.POST, request.FILES, instance=user)
            if form.is_valid() and user_form.is_valid():
                user_form.save()
                form.save()
                messages.success(request, 'Company profile updated successfully!')
                return redirect('recruiter_dashboard')
        else:
            form = RecruiterProfileForm(instance=profile)
            user_form = UserUpdateForm(instance=user)
        return render(request, 'accounts/setup_recruiter.html', {'form': form, 'user_form': user_form})


@login_required
def profile_view(request):
    return redirect('setup_profile')
