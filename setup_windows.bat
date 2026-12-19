@echo off
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe (
  py -3.12 -m venv .venv
  if errorlevel 1 goto fail
)
.venv\Scripts\python.exe -m pip install -r requirements.txt
if errorlevel 1 goto fail
.venv\Scripts\python.exe -m database.ingestion
if errorlevel 1 goto fail
echo Setup complete. Double click run_windows.bat or open dashboard\index.html.
pause
exit /b 0
:fail
echo Setup failed. Confirm Python 3.12 is installed and check the error above.
pause
exit /b 1
