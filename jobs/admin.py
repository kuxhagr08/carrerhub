from django.contrib import admin
from .models import Job, Application, Category, SavedJob


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'icon']


@admin.register(Job)
class JobAdmin(admin.ModelAdmin):
    list_display = ['title', 'company_name', 'job_type', 'location', 'is_active', 'deadline', 'created_at']
    list_filter = ['job_type', 'is_active', 'experience', 'category']
    search_fields = ['title', 'company_name', 'location']
    list_editable = ['is_active']
    date_hierarchy = 'created_at'
    ordering = ['-created_at']


@admin.register(Application)
class ApplicationAdmin(admin.ModelAdmin):
    list_display = ['applicant', 'job', 'status', 'applied_at']
    list_filter = ['status']
    search_fields = ['applicant__username', 'job__title']
    list_editable = ['status']


@admin.register(SavedJob)
class SavedJobAdmin(admin.ModelAdmin):
    list_display = ['user', 'job', 'saved_at']
