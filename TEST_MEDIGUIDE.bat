@echo off
title MediGuide AI - Test Suite
cd /d "%~dp0"
echo Running MediGuide AI automated tests...
echo.
".venv\Scripts\pytest.exe" -v
echo.
pause
