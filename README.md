# JobTrack – Job Application Management System

A Django-based web application designed to help job seekers manage and track their job applications in one place.

## Overview

JobTrack helps users organize their job search, monitor application progress, manage interview schedules, and track follow-up reminders through a centralized dashboard.

## Features

- User Registration, Login and Logout
- Dashboard with application statistics
- Add, Edit and Delete Job Applications
- Track application statuses:
  - Applied
  - Interview
  - Selected
  - Rejected
- Search and filter job applications
- Interview date tracking
- HR contact details and application notes
- Follow-up date tracking
- Interview and follow-up reminders
- Export job application data to Excel
- Export reports to PDF
- Dashboard charts and analytics


## Application Screenshots

### Dashboard
![JobTrack Dashboard](screenshots/dashboard.png)

### My Jobs
![My Jobs](screenshots/my_jobs.png)

### Add Job Application
![Add Job](screenshots/add_job.png)


## Technologies Used

- Python
- Django
- MySQL
- HTML5
- CSS3
- Bootstrap
- JavaScript

## Project Structure

```text
JobTrack/
├── applications/
│   ├── management/
│   ├── migrations/
│   ├── templates/
│   ├── models.py
│   ├── views.py
│   └── admin.py
├── jobtrack/
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── manage.py
└── Requirements.txt
```

## Installation and Setup

1. Clone the repository:

```bash
git clone https://github.com/Manikanta-26/JobTrack.git
cd JobTrack/JobTrack
```

2. Create and activate a virtual environment.

3. Install dependencies:

```bash
pip install -r Requirements.txt
```

4. Configure your `.env` file with your local database settings.

5. Apply migrations:

```bash
python manage.py migrate
```

6. Create an administrator account:

```bash
python manage.py createsuperuser
```

7. Start the development server:

```bash
python manage.py runserver
```

8. Open `http://127.0.0.1:8000/` in your browser.

## Database

MySQL is used for storing user accounts and job application information.

## Author

**Manikanta**

GitHub: https://github.com/Manikanta-26

---

Developed as a project to simplify and organize the job application tracking process.