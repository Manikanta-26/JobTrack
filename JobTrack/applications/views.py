
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from django.db import models
from django.core.paginator import Paginator
from django.http import HttpResponse

from openpyxl import Workbook

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import (
    SimpleDocTemplate,
    Table,
    TableStyle,
    Paragraph,
    Spacer
)

from .models import JobApplication




# Dashboard
@login_required
def home(request):
    jobs = JobApplication.objects.filter(user=request.user)

    total_jobs = jobs.count()
    applied_count = jobs.filter(status='Applied').count()
    interview_count = jobs.filter(status='Interview').count()
    selected_count = jobs.filter(status='Selected').count()
    rejected_count = jobs.filter(status='Rejected').count()

    # Application success rate
    success_rate = (
        round((selected_count / total_jobs) * 100, 2)
        if total_jobs > 0 else 0
    )

    # Interview conversion rate
    interview_conversion = (
        round((selected_count / interview_count) * 100, 2)
        if interview_count > 0 else 0
    )

    # Monthly application statistics
    monthly_data = (
        jobs.annotate(
            month=models.functions.TruncMonth('application_date')
        )
        .values('month')
        .annotate(total=models.Count('id'))
        .order_by('month')
    )

    # Upcoming interviews
    upcoming_interviews = jobs.filter(
        interview_date__isnull=False,
        interview_date__gte=timezone.now()
    ).order_by('interview_date')[:5]

    today = timezone.localdate()

    # Overdue follow-ups
    overdue_followups = jobs.filter(
        follow_up_date__lt=today
    ).exclude(
        status__in=['Selected', 'Rejected']
    ).order_by('follow_up_date')

    # Follow-ups due today
    today_followups = jobs.filter(
        follow_up_date=today
    ).exclude(
        status__in=['Selected', 'Rejected']
    ).order_by('follow_up_date')

    # Upcoming follow-ups
    upcoming_followups = jobs.filter(
        follow_up_date__gt=today
    ).exclude(
        status__in=['Selected', 'Rejected']
    ).order_by('follow_up_date')[:5]

    context = {
        'total_jobs': total_jobs,
        'applied_count': applied_count,
        'interview_count': interview_count,
        'selected_count': selected_count,
        'rejected_count': rejected_count,

        'success_rate': success_rate,
        'interview_conversion': interview_conversion,

        'recent_jobs': jobs.order_by('-created_at')[:5],
        'recent_activity': jobs.order_by('-created_at')[:5],

        'chart_data': [
            applied_count,
            interview_count,
            selected_count,
            rejected_count,
        ],

        'monthly_labels': [
            item['month'].strftime('%b %Y')
            for item in monthly_data
        ],

        'monthly_counts': [
            item['total']
            for item in monthly_data
        ],

        'upcoming_interviews': upcoming_interviews,

        'overdue_followups': overdue_followups,
        'today_followups': today_followups,
        'upcoming_followups': upcoming_followups,
    }

    return render(
        request,
        'applications/dashboard.html',
        context
    )


# User Registration
def register(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')

        if password != confirm_password:
            messages.error(request, 'Passwords do not match.')
            return redirect('register')

        if User.objects.filter(username=username).exists():
            messages.error(request, 'Username already exists.')
            return redirect('register')

        User.objects.create_user(
            username=username,
            email=email,
            password=password
        )

        messages.success(
            request,
            'Registration successful. Please login.'
        )

        return redirect('login')

    return render(request, 'applications/register.html')


# User Login
def user_login(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:
            login(request, user)
            return redirect('home')

        messages.error(request, 'Invalid username or password.')

    return render(request, 'applications/login.html')


# User Logout
@login_required
def user_logout(request):
    logout(request)
    return redirect('login')



# Add Job Application
@login_required
def add_job(request):
    if request.method == 'POST':
        JobApplication.objects.create(
            user=request.user,
            company_name=request.POST.get('company_name'),
            job_title=request.POST.get('job_title'),
            job_location=request.POST.get('job_location'),
            job_type=request.POST.get('job_type'),
            salary=request.POST.get('salary'),
            application_date=request.POST.get('application_date'),
            status=request.POST.get('status') or 'Applied',
            interview_date=request.POST.get('interview_date') or None,
            job_link=request.POST.get('job_link'),
            description=request.POST.get('description'),

            # New fields
            notes=request.POST.get('notes', ''),
            hr_name=request.POST.get('hr_name', ''),
            hr_email=request.POST.get('hr_email', ''),
            hr_phone=request.POST.get('hr_phone', ''),
            follow_up_date=request.POST.get('follow_up_date') or None
        )

        messages.success(
            request,
            'Job application added successfully!'
        )

        return redirect('my_jobs')

    return render(request, 'applications/add_job.html')


# My Job Applications
@login_required
def my_jobs(request):
    jobs = JobApplication.objects.filter(user=request.user)

    search_query = request.GET.get('search', '')

    if search_query:
        jobs = jobs.filter(
            models.Q(company_name__icontains=search_query) |
            models.Q(job_title__icontains=search_query)
        )

    status_filter = request.GET.get('status', '')

    if status_filter in [
        'Applied',
        'Interview',
        'Selected',
        'Rejected'
    ]:
        jobs = jobs.filter(status=status_filter)

    jobs = jobs.order_by('-created_at')

    paginator = Paginator(jobs, 5)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'jobs': page_obj,
        'page_obj': page_obj,
        'search_query': search_query,
        'status_filter': status_filter,
    }

    return render(
        request,
        'applications/my_jobs.html',
        context
    )


# Edit Job Application
@login_required
def edit_job(request, job_id):
    job = get_object_or_404(
        JobApplication,
        id=job_id,
        user=request.user
    )

    if request.method == 'POST':
        job.company_name = request.POST.get('company_name')
        job.job_title = request.POST.get('job_title')
        job.job_location = request.POST.get('job_location')
        job.job_type = request.POST.get('job_type')
        job.salary = request.POST.get('salary')
        job.application_date = request.POST.get('application_date')
        job.status = request.POST.get('status') or 'Applied'
        job.interview_date = request.POST.get('interview_date') or None
        job.job_link = request.POST.get('job_link')
        job.description = request.POST.get('description')

        # New fields
        job.notes = request.POST.get('notes', '')
        job.hr_name = request.POST.get('hr_name', '')
        job.hr_email = request.POST.get('hr_email', '')
        job.hr_phone = request.POST.get('hr_phone', '')
        job.follow_up_date = request.POST.get('follow_up_date') or None

        job.save()

        messages.success(
            request,
            'Job application updated successfully!'
        )

        return redirect('my_jobs')

    return render(
        request,
        'applications/edit_job.html',
        {'job': job}
    )



# Delete Job Application
@login_required
def delete_job(request, job_id):
    job = get_object_or_404(
        JobApplication,
        id=job_id,
        user=request.user
    )

    if request.method == 'POST':
        job.delete()

        messages.success(
            request,
            'Job application deleted successfully!'
        )

    return redirect('my_jobs')


# Update Application Status
@login_required
def update_status(request, job_id):
    job = get_object_or_404(
        JobApplication,
        id=job_id,
        user=request.user
    )

    if request.method == 'POST':
        new_status = request.POST.get('status')

        valid_statuses = [
            'Applied',
            'Interview',
            'Selected',
            'Rejected'
        ]

        if new_status in valid_statuses:
            job.status = new_status
            job.save()

            messages.success(
                request,
                'Application status updated successfully!'
            )
        else:
            messages.error(
                request,
                'Invalid application status.'
            )

    return redirect('my_jobs')


# User Profile
@login_required
def profile(request):
    jobs = JobApplication.objects.filter(user=request.user)

    context = {
        'user': request.user,
        'total_jobs': jobs.count(),
        'applied_count': jobs.filter(status='Applied').count(),
        'interview_count': jobs.filter(status='Interview').count(),
        'selected_count': jobs.filter(status='Selected').count(),
        'rejected_count': jobs.filter(status='Rejected').count(),
    }

    return render(
        request,
        'applications/profile.html',
        context
    )


# Export Job Applications to Excel
@login_required
def export_jobs(request):
    jobs = JobApplication.objects.filter(
        user=request.user
    ).order_by('-created_at')

    workbook = Workbook()
    worksheet = workbook.active
    worksheet.title = "My Job Applications"

    headers = [
        'Company Name',
        'Job Title',
        'Location',
        'Job Type',
        'Salary',
        'Application Date',
        'Interview Date',
        'Status',
        'Job Link',
        'Description',
    ]

    worksheet.append(headers)

    for job in jobs:
        worksheet.append([
            job.company_name,
            job.job_title,
            job.job_location,
            job.job_type,
            job.salary,
            job.application_date,
            job.interview_date.replace(tzinfo=None)
            if job.interview_date else None,
            job.status,
            job.job_link,
            job.description,
        ])

    response = HttpResponse(
        content_type=(
            'application/vnd.openxmlformats-officedocument.'
            'spreadsheetml.sheet'
        )
    )

    response['Content-Disposition'] = (
        'attachment; filename="JobTrack_Applications.xlsx"'
    )

    workbook.save(response)

    return response


# Export Job Applications to PDF
@login_required
def export_jobs_pdf(request):
    jobs = JobApplication.objects.filter(
        user=request.user
    ).order_by('-created_at')

    response = HttpResponse(
        content_type='application/pdf'
    )

    response['Content-Disposition'] = (
        'attachment; filename="JobTrack_Applications.pdf"'
    )

    document = SimpleDocTemplate(
        response,
        pagesize=landscape(A4),
        rightMargin=25,
        leftMargin=25,
        topMargin=30,
        bottomMargin=30,
    )

    styles = getSampleStyleSheet()
    elements = []

    elements.append(
        Paragraph(
            "JobTrack - Job Applications Report",
            styles['Title']
        )
    )

    elements.append(Spacer(1, 20))

    data = [[
        'Company',
        'Job Title',
        'Location',
        'Applied Date',
        'Interview Date',
        'Status',
    ]]

    for job in jobs:
        interview_date = (
            job.interview_date.strftime('%d-%m-%Y %I:%M %p')
            if job.interview_date else 'Not scheduled'
        )

        data.append([
            job.company_name,
            job.job_title,
            job.job_location,
            job.application_date.strftime('%d-%m-%Y'),
            interview_date,
            job.status,
        ])

    table = Table(
        data,
        repeatRows=1,
        colWidths=[115, 115, 100, 85, 125, 75]
    )

    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1E3A8A')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 8),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('PADDING', (0, 0), (-1, -1), 7),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        (
            'ROWBACKGROUNDS',
            (0, 1),
            (-1, -1),
            [colors.white, colors.HexColor('#EFF6FF')]
        ),
    ]))

    elements.append(table)
    document.build(elements)

    return response


@login_required
def export_dashboard_pdf(request):

    jobs = JobApplication.objects.filter(user=request.user)

    total_jobs = jobs.count()
    applied_count = jobs.filter(status='Applied').count()
    interview_count = jobs.filter(status='Interview').count()
    selected_count = jobs.filter(status='Selected').count()
    rejected_count = jobs.filter(status='Rejected').count()

    success_rate = (
        round((selected_count / total_jobs) * 100, 2)
        if total_jobs else 0
    )

    interview_conversion = (
        round((selected_count / interview_count) * 100, 2)
        if interview_count else 0
    )

    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = (
        'attachment; filename="JobTrack_Dashboard_Report.pdf"'
    )

    document = SimpleDocTemplate(
        response,
        pagesize=A4,
        rightMargin=40,
        leftMargin=40,
        topMargin=40,
        bottomMargin=40
    )

    styles = getSampleStyleSheet()
    elements = []

    elements.append(
        Paragraph("JobTrack - Dashboard Report", styles['Title'])
    )

    elements.append(Spacer(1, 20))

    elements.append(
        Paragraph(
            f"Report Generated: {timezone.now().strftime('%d-%m-%Y %I:%M %p')}",
            styles['Normal']
        )
    )

    elements.append(Spacer(1, 20))

    data = [
        ['Metric', 'Count'],
        ['Total Applications', total_jobs],
        ['Applied', applied_count],
        ['Interviews', interview_count],
        ['Selected', selected_count],
        ['Rejected', rejected_count],
        ['Application Success Rate', f'{success_rate}%'],
        ['Interview Conversion Rate', f'{interview_conversion}%'],
    ]

    table = Table(data, colWidths=[300, 150])

    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1E3A8A')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('PADDING', (0, 0), (-1, -1), 9),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1),
         [colors.white, colors.HexColor('#EFF6FF')]),
    ]))

    elements.append(table)

    document.build(elements)

    return response

    if not upcoming_jobs.exists():
        messages.info(
            request,
            "No interviews scheduled for tomorrow."
        )
        return redirect('home')

    for job in upcoming_jobs:
        send_mail(
            subject=f"Interview Reminder - {job.company_name}",
            message=(
                f"Hello {request.user.username},\n\n"
                f"This is a reminder for your upcoming interview.\n\n"
                f"Company: {job.company_name}\n"
                f"Job Title: {job.job_title}\n"
                f"Interview Date: {job.interview_date}\n\n"
                "Good luck!"
            ),
            from_email=None,
            recipient_list=[request.user.email] if request.user.email else [],
            fail_silently=False,
        )

    messages.success(
        request,
        f"Interview reminder emails generated for {upcoming_jobs.count()} interview(s)."
    )

    return redirect('home')


@login_required
def send_interview_reminders(request):

    from django.core.mail import send_mail
    from datetime import timedelta

    today = timezone.localdate()
    tomorrow = today + timedelta(days=1)

    upcoming_jobs = JobApplication.objects.filter(
        user=request.user,
        interview_date__date=tomorrow,
        interview_reminder_sent_for__isnull=True
    )

    for job in upcoming_jobs:
        send_mail(
            subject='JobTrack - Interview Reminder',
            message=(
                f"Hello {request.user.username},\n\n"
                f"This is a reminder for your upcoming interview.\n\n"
                f"Company: {job.company_name}\n"
                f"Position: {job.job_title}\n"
                f"Interview Date: {job.interview_date}\n\n"
                "Best wishes!\nJobTrack"
            ),
            from_email=None,
            recipient_list=[request.user.email],
            fail_silently=False,
        )

        job.interview_reminder_sent_for = timezone.now()
        job.save(update_fields=['interview_reminder_sent_for'])

    messages.success(
        request,
        f'{upcoming_jobs.count()} new interview reminder(s) processed.'
    )

    return redirect('home')


@login_required
def send_followup_reminders(request):

    from django.core.mail import send_mail
    from datetime import timedelta

    today = timezone.localdate()
    tomorrow = today + timedelta(days=1)

    followup_jobs = JobApplication.objects.filter(
        user=request.user,
        follow_up_date__lte=tomorrow,
        follow_up_date__isnull=False,
        followup_reminder_sent_for__isnull=True
    ).exclude(
        status__in=['Selected', 'Rejected']
    ).order_by('follow_up_date')

    for job in followup_jobs:

        send_mail(
            subject='JobTrack - Follow-up Reminder',
            message=(
                f"Hello {request.user.username},\n\n"
                f"You have a job application follow-up.\n\n"
                f"Company: {job.company_name}\n"
                f"Position: {job.job_title}\n"
                f"HR Name: {job.hr_name or 'Not provided'}\n"
                f"Follow-up Date: {job.follow_up_date}\n"
                f"Notes: {job.notes or 'No notes'}\n\n"
                "Please follow up on your application.\n\n"
                "JobTrack"
            ),
            from_email=None,
            recipient_list=[request.user.email],
            fail_silently=False,
        )

        job.followup_reminder_sent_for = today
        job.save(update_fields=['followup_reminder_sent_for'])

    messages.success(
        request,
        f'{followup_jobs.count()} new follow-up reminder(s) processed.'
    )

    return redirect('home')
