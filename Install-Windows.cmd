@echo off
cd /d "%~dp0"
py -3.14 -V >nul 2>&1
if errorlevel 1 (
  py -3 -m venv .venv || goto failed
) else (
  py -3.14 -m venv .venv || goto failed
)
.venv\Scripts\python -m pip install -r requirements.txt || goto failed
.venv\Scripts\python -m unittest || goto failed
call Start-MailOS.cmd
exit /b
:failed
echo Install failed. Check Python 3.12 or 3.14 and internet connectivity.
pause
exit /b 1
