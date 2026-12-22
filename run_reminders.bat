@echo off

cd /d "C:\Users\pc\Desktop\JobTrack\JobTrack"

call "..\venv\Scripts\activate.bat"

python manage.py send_reminders

pause