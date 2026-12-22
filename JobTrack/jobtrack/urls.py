
from django.contrib import admin
from django.urls import path
from applications import views

urlpatterns = [
    path('admin/', admin.site.urls),

    path('', views.home, name='home'),

    path('register/', views.register, name='register'),

    path('login/', views.user_login, name='login'),

    path('logout/', views.user_logout, name='logout'),

    path('add-job/', views.add_job, name='add_job'),

    path('my-jobs/', views.my_jobs, name='my_jobs'),

    path('export-jobs/', views.export_jobs, name='export_jobs'),

    path('export-jobs-pdf/', views.export_jobs_pdf, name='export_jobs_pdf'),

    path('export-dashboard-pdf/', views.export_dashboard_pdf, name='export_dashboard_pdf'),

    path('profile/', views.profile, name='profile'),

    path('edit-job/<int:job_id>/', views.edit_job, name='edit_job'),

    path('delete-job/<int:job_id>/', views.delete_job, name='delete_job'),

    path('update-status/<int:job_id>/', views.update_status, name='update_status'),

    path(
    'send-interview-reminders/',
    views.send_interview_reminders,
    name='send_interview_reminders'
),
    
    path('send-followup-reminders/', views.send_followup_reminders, name='send_followup_reminders'),
]
