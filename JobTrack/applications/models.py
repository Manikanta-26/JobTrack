
from django.db import models
from django.contrib.auth.models import User


class JobApplication(models.Model):

    STATUS_CHOICES = [
        ('Applied', 'Applied'),
        ('Interview', 'Interview'),
        ('Selected', 'Selected'),
        ('Rejected', 'Rejected'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE)

    company_name = models.CharField(max_length=200)
    job_title = models.CharField(max_length=200)
    job_location = models.CharField(max_length=200)
    job_type = models.CharField(max_length=100)

    salary = models.CharField(max_length=100, blank=True)
    application_date = models.DateField()

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='Applied'
    )

    interview_date = models.DateTimeField(null=True, blank=True)
    job_link = models.URLField(blank=True)
    description = models.TextField(blank=True)

    notes = models.TextField(blank=True)
    hr_name = models.CharField(max_length=150, blank=True)
    hr_email = models.EmailField(blank=True)
    hr_phone = models.CharField(max_length=20, blank=True)
    follow_up_date = models.DateField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    # Reminder tracking fields
    interview_reminder_sent_for = models.DateTimeField(
        null=True,
        blank=True
    )

    followup_reminder_sent_for = models.DateField(
        null=True,
        blank=True
    )

    def __str__(self):
        return f"{self.company_name} - {self.job_title}"
