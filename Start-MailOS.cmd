@echo off
cd /d "%~dp0"
echo MailOS runs at http://127.0.0.1:8000
.venv\Scripts\python start.py --open
pause
