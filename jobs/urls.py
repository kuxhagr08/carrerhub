from django.urls import path
from . import views

urlpatterns = [
    path('', views.job_list, name='job_list'),
    path('search/', views.ajax_job_search, name='ajax_job_search'),
    path('<int:pk>/', views.job_detail, name='job_detail'),
    path('<int:pk>/apply/', views.apply_job, name='apply_job'),
    path('<int:pk>/quick-apply/', views.quick_apply, name='quick_apply'),
    path('<int:pk>/save/', views.save_job, name='save_job'),
    path('my-applications/', views.my_applications, name='my_applications'),
    # Candidate
    path('dashboard/candidate/', views.candidate_dashboard, name='candidate_dashboard'),
    # Recruiter
    path('dashboard/recruiter/', views.recruiter_dashboard, name='recruiter_dashboard'),
    path('post/', views.post_job, name='post_job'),
    path('<int:pk>/edit/', views.edit_job, name='edit_job'),
    path('<int:pk>/delete/', views.delete_job, name='delete_job'),
    path('<int:pk>/toggle/', views.toggle_job_status, name='toggle_job_status'),
    path('manage/', views.manage_jobs, name='manage_jobs'),
    path('<int:pk>/applications/', views.job_applications, name='job_applications'),
    path('<int:pk>/applications/export/', views.export_applications_csv, name='export_applications_csv'),
    path('<int:pk>/applications/bulk/', views.bulk_update_applications, name='bulk_update_applications'),
    path('application/<int:pk>/update/', views.update_application, name='update_application'),
    path('suggested-candidates/', views.suggested_candidates, name='suggested_candidates'),
    
    path('my-interviews/', views.my_interviews, name='my_interviews'),
    path('job-alerts/', views.job_alerts, name='job_alerts'),
    path('job-alerts/<int:pk>/delete/', views.delete_job_alert, name='delete_job_alert'),
    path('company-reviews/', views.company_reviews, name='company_reviews'),
    
    path('notifications/', views.notifications, name='notifications'),
    path('collections/', views.job_collections, name='job_collections'),
    path('<int:job_id>/collections/add/', views.add_to_collection, name='add_to_collection'),
]
