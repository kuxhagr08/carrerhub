from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    CANDIDATE = 'candidate'
    RECRUITER = 'recruiter'
    ROLE_CHOICES = [
        (CANDIDATE, 'Candidate'),
        (RECRUITER, 'Recruiter'),
    ]
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default=CANDIDATE)
    phone = models.CharField(max_length=15, blank=True)
    profile_pic = models.ImageField(upload_to='profiles/', blank=True, null=True)
    bio = models.TextField(blank=True)

    def is_recruiter(self):
        return self.role == self.RECRUITER

    def is_candidate(self):
        return self.role == self.CANDIDATE

    def __str__(self):
        return f"{self.username} ({self.role})"


class CandidateProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='candidate_profile')
    skills = models.TextField(blank=True, help_text="Comma-separated skills")
    education = models.TextField(blank=True)
    experience = models.TextField(blank=True)
    portfolio_url = models.URLField(blank=True)
    resume = models.FileField(upload_to='resumes/', blank=True, null=True)
    location = models.CharField(max_length=100, blank=True)
    linkedin = models.URLField(blank=True)
    github = models.URLField(blank=True)
    VISIBILITY_CHOICES = [
        ('active', 'Actively Looking'),
        ('open', 'Open to Offers'),
        ('hidden', 'Not Looking'),
    ]
    visibility = models.CharField(max_length=20, choices=VISIBILITY_CHOICES, default='active')
    created_at = models.DateTimeField(auto_now_add=True)

    def get_skills_list(self):
        return [s.strip() for s in self.skills.split(',') if s.strip()]

    def __str__(self):
        return f"Candidate: {self.user.get_full_name() or self.user.username}"


class RecruiterProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='recruiter_profile')
    company_name = models.CharField(max_length=200)
    company_logo = models.ImageField(upload_to='company_logos/', blank=True, null=True)
    company_website = models.URLField(blank=True)
    company_description = models.TextField(blank=True)
    industry = models.CharField(max_length=100, blank=True)
    company_size = models.CharField(max_length=50, blank=True)
    location = models.CharField(max_length=100, blank=True)
    is_verified = models.BooleanField(default=False, help_text="Verified employers are trusted by CareerHub")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Recruiter: {self.company_name}"
