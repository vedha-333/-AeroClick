@echo off
cd /d "%~dp0"
if not exist "venv\Scripts\python.exe" (
    echo Set up the virtual environment using README.md first.
    pause
    exit /b 1
)
"venv\Scripts\python.exe" dashboard.py
if errorlevel 1 pause
