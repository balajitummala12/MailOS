@echo off
cd /d "%~dp0"
echo Close the previous MailOS server with Ctrl+C before continuing.
echo Back up the old data folder containing mail.db and master.key first.
echo Select the OLD MailOS folder containing app.py in the folder picker.
echo This copies your private data to the new release and leaves the old copy intact.
pause
py -3 migrate.py
if errorlevel 1 goto failed
call Install-Windows.cmd
exit /b
:failed
echo Upgrade cancelled or incomplete. No existing database was replaced.
pause
exit /b 1
