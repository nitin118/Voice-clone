@echo off
cd /d "%~dp0"
.venv\Scripts\python.exe speak.py
if errorlevel 1 (
  pause
  exit /b 1
)
start "" "output"
pause
