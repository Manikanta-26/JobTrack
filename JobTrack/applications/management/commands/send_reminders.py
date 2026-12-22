
from datetime import timedelta

from django.core.management.base import BaseCommand
from django.core.mail import send_mail
from django.utils import timezone

from applications.models import JobApplication  


class Command(BaseCommand):
    help = 'Send automatic interview and follow-up reminders'

    def handle(self, *args, **kwargs):

        today = timezone.localdate()
        tomorrow = today + timedelta(days=1)

        interview_count = 0
        followup_count = 0

        jobs = JobApplication.objects.select_related('user').all()

        for job in jobs:

            user = job.user

            if not user.email:
                continue

            # Interview reminders
            if (
                job.interview_date
                and job.interview_date.date() == tomorrow
                and job.interview_reminder_sent_for is None
            ):

                sent = send_mail(
                    'JobTrack - Interview Reminder',
                    (
                        f'Hello {user.username},\n\n'
                        f'Company: {job.company_name}\n'
                        f'Position: {job.job_title}\n'
                        f'Interview Date: {job.interview_date}\n\n'
                        'Best wishes!\nJobTrack'
                    ),
                    None,
                    [user.email],
                    fail_silently=False,
                )

                if sent:
                    job.interview_reminder_sent_for = timezone.now()
                    job.save(update_fields=['interview_reminder_sent_for'])
                    interview_count += 1

            # Follow-up reminders
            if (
                job.follow_up_date
                and job.follow_up_date <= tomorrow
                and job.followup_reminder_sent_for is None
                and job.status not in ['Selected', 'Rejected']
            ):

                sent = send_mail(
                    'JobTrack - Follow-up Reminder',
                    (
                        f'Hello {user.username},\n\n'
                        f'Company: {job.company_name}\n'
                        f'Position: {job.job_title}\n'
                        f'HR Name: {job.hr_name or "Not provided"}\n'
                        f'Follow-up Date: {job.follow_up_date}\n'
                        f'Notes: {job.notes or "No notes"}\n\n'
                        'Please follow up on your application.\n\n'
                        'JobTrack'
                    ),
                    None,
                    [user.email],
                    fail_silently=False,
                )

                if sent:
                    job.followup_reminder_sent_for = today
                    job.save(update_fields=['followup_reminder_sent_for'])
                    followup_count += 1

        self.stdout.write(
            self.style.SUCCESS(
                f'Interview reminders sent: {interview_count}\n'
                f'Follow-up reminders sent: {followup_count}'
            )
        )
