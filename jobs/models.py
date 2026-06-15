from django.db import models
from django.utils import timezone
from accounts.models import User


class Category(models.Model):
    name = models.CharField(max_length=100)
    icon = models.CharField(max_length=50, default='💼')

    def __str__(self):
        return self.name

    class Meta:
        verbose_name_plural = 'Categories'


class Job(models.Model):
    FULL_TIME = 'full-time'
    PART_TIME = 'part-time'
    REMOTE = 'remote'
    INTERNSHIP = 'internship'
    CONTRACT = 'contract'

    JOB_TYPE_CHOICES = [
        (FULL_TIME, 'Full-Time'),
        (PART_TIME, 'Part-Time'),
        (REMOTE, 'Remote'),
        (INTERNSHIP, 'Internship'),
        (CONTRACT, 'Contract'),
    ]

    EXPERIENCE_CHOICES = [
        ('fresher', 'Fresher (0 years)'),
        ('1-2', '1-2 Years'),
        ('3-5', '3-5 Years'),
        ('5-8', '5-8 Years'),
        ('8+', '8+ Years'),
    ]

    posted_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='posted_jobs')
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank=True)
    title = models.CharField(max_length=200)
    company_name = models.CharField(max_length=200)
    company_logo = models.ImageField(upload_to='job_logos/', blank=True, null=True)
    location = models.CharField(max_length=150)
    job_type = models.CharField(max_length=20, choices=JOB_TYPE_CHOICES, default=FULL_TIME)
    experience = models.CharField(max_length=20, choices=EXPERIENCE_CHOICES, default='fresher')
    salary_min = models.PositiveIntegerField(default=0, help_text='Monthly salary in INR')
    salary_max = models.PositiveIntegerField(default=0, help_text='Monthly salary in INR')
    description = models.TextField()
    requirements = models.TextField()
    skills_required = models.TextField(help_text='Comma separated skills')
    benefits = models.TextField(blank=True)
    custom_questions = models.JSONField(blank=True, null=True, help_text="List of screening questions")
    deadline = models.DateField()
    vacancies = models.PositiveIntegerField(default=1)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def get_skills_list(self):
        return [s.strip() for s in self.skills_required.split(',') if s.strip()]

    def get_salary_display(self):
        if self.salary_min and self.salary_max:
            return f"₹{self.salary_min:,} - ₹{self.salary_max:,}/mo"
        return "Negotiable"

    @property
    def estimated_market_salary(self):
        # Basic algorithm to estimate salary based on experience
        base = 25000
        if self.experience == '1-2':
            base += 15000
        elif self.experience == '3-5':
            base += 35000
        elif self.experience == '5-8':
            base += 60000
        elif self.experience == '8+':
            base += 100000
        
        # Add 20% variance for the range
        return f"₹{base:,} - ₹{int(base * 1.2):,}/mo (Est.)"

    def is_expired(self):
        from django.utils import timezone
        return self.deadline < timezone.now().date()

    def applications_count(self):
        return self.applications.count()

    def __str__(self):
        return f"{self.title} at {self.company_name}"

    class Meta:
        ordering = ['-created_at']


class Application(models.Model):
    PENDING = 'pending'
    REVIEWED = 'reviewed'
    SHORTLISTED = 'shortlisted'
    ACCEPTED = 'accepted'
    REJECTED = 'rejected'

    STATUS_CHOICES = [
        (PENDING, 'Pending'),
        (REVIEWED, 'Reviewed'),
        (SHORTLISTED, 'Shortlisted'),
        (ACCEPTED, 'Accepted'),
        (REJECTED, 'Rejected'),
    ]

    job = models.ForeignKey(Job, on_delete=models.CASCADE, related_name='applications')
    applicant = models.ForeignKey(User, on_delete=models.CASCADE, related_name='applications')
    resume = models.FileField(upload_to='applications/', blank=True, null=True)
    cover_letter = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=PENDING)
    applied_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    custom_answers = models.JSONField(blank=True, null=True)
    recruiter_notes = models.TextField(blank=True)

    def __str__(self):
        return f"{self.applicant.username} → {self.job.title}"

    class Meta:
        unique_together = ['job', 'applicant']
        ordering = ['-applied_at']


class SavedJob(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='saved_jobs')
    job = models.ForeignKey(Job, on_delete=models.CASCADE, related_name='saved_by')
    saved_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ['user', 'job']


# ─── New Features Models ──────────────────────────────────────────────────────

class JobCollection(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='job_collections')
    name = models.CharField(max_length=100)
    jobs = models.ManyToManyField(Job, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username}'s {self.name}"


class Interview(models.Model):
    application = models.OneToOneField(Application, on_delete=models.CASCADE, related_name='interview')
    scheduled_time = models.DateTimeField()
    location_or_link = models.CharField(max_length=255)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Interview for {self.application}"


class CompanyReview(models.Model):
    candidate = models.ForeignKey(User, on_delete=models.CASCADE, related_name='company_reviews')
    company_name = models.CharField(max_length=200)
    rating = models.PositiveIntegerField(choices=[(i, str(i)) for i in range(1, 6)])
    review_text = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.company_name} - {self.rating} stars"


class Notification(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    message = models.CharField(max_length=255)
    link = models.CharField(max_length=255, blank=True)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"To {self.user.username}: {self.message}"

    class Meta:
        ordering = ['-created_at']


class JobAlert(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='job_alerts')
    keyword = models.CharField(max_length=100)
    location = models.CharField(max_length=100, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Alert for {self.user.username}: {self.keyword}"

