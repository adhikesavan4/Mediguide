@echo off
title MediGuide AI Server
cd /d "%~dp0"

echo ============================================
echo   MediGuide AI - Smart Healthcare Platform
echo ============================================
echo.

if not exist ".venv\Scripts\python.exe" (
    echo [ERROR] Virtual environment not found at .venv\Scripts\python.exe
    echo Creating virtual environment and installing dependencies...
    python -m venv .venv
    ".venv\Scripts\pip.exe" install -r requirements.txt
)

set "FLASK_APP=run.py"

if not exist "instance\mediguide.db" (
    echo Setting up local database and seed data...
    ".venv\Scripts\flask.exe" db upgrade
    ".venv\Scripts\python.exe" seed\seed_data.py
)

netstat -ano | findstr ":5000 " | findstr "LISTENING" >nul 2>&1
if %errorlevel%==0 (
    echo MediGuide AI is already running on http://127.0.0.1:5000
    start "" "http://127.0.0.1:5000"
    pause
    exit /b 0
)

echo Opening http://127.0.0.1:5000 in your browser...
start "" cmd /c "timeout /t 2 /nobreak >nul & start "" http://127.0.0.1:5000"

echo Starting server... (Press Ctrl+C to stop)
echo.
".venv\Scripts\python.exe" run.py
pause
