# MediGuide AI – Smart Healthcare Assistance System

MediGuide AI is a beginner-friendly, full-stack educational healthcare assistance prototype built with **Python Flask**, **SQLite**, **HTML/CSS/JavaScript**, and **Bootstrap 5**.

> **Important Educational Notice:** This application is strictly for **educational and demonstration purposes only**. It does **not** provide medical diagnoses, real clinical reports, or verified doctor listings, and must never replace professional medical advice.

## Features

1. **Home Page & Global Search** (`/`, `/search`): Healthcare-themed landing page, search bar across health information, symptoms, and sample doctors, plus feature cards.
2. **User Authentication** (`/register`, `/login`, `/logout`): Salted password hashing (`werkzeug.security`), CSRF protection, session cookies, and a pre-seeded demo patient account (`demo@mediguide.local` / `DemoPass123!`).
3. **User Dashboard** (`/dashboard`): Overview of saved lab reports, online consultation requests, and offline clinic appointments.
4. **AI Symptom Checker** (`/symptom-checker`): Interactive symptom chips + free-text input analyzed by a Python educational matching engine (`mediguide/symptom_ai.py`) with urgent red-flag detection and clear non-diagnosis disclaimers.
5. **Lab Report Analysis** (`/lab-report-analysis`): Upload `.txt`, `.csv`, `.json`, or `.pdf` reports (or load built-in sample reports), extract numeric values, compare against typical educational reference ranges, and view simple plain-English explanations (`mediguide/lab_parser.py`).
6. **Doctor Finder** (`/doctor-finder`): Filter sample clinic directory profiles by location, specialization, and consultation mode, with Google Maps API integration (`GOOGLE_MAPS_API_KEY`) and direct Google Maps link fallback.
7. **Online Consultation** (`/online-consultation`): Request an online consultation, track demo status, and launch a simulated video consultation integration placeholder modal.
8. **Offline Appointment** (`/offline-appointment`): Filter sample clinics by city, book preferred date and time, view appointment details, and open directions.
9. **User Profile** (`/profile`): Update personal/health notes and change account password securely.

## Database Schema (SQLite)

Initialized automatically in `mediguide.db` via `mediguide/database.py` with the 7 core tables:
- `Users`
- `Symptoms`
- `Health_Information`
- `Lab_Reports`
- `Doctors`
- `Appointments`
- `Consultations`

## Quick Start

1. Activate the virtual environment (or create one):
   ```powershell
   .\.venv\Scripts\Activate.ps1
   ```
   *(If setting up fresh: `python -m venv .venv`, activate it, then `pip install -r requirements.txt`)*

2. *(Optional)* Configure Google Maps API key for embedded interactive maps:
   ```powershell
   $env:GOOGLE_MAPS_API_KEY="your_api_key_here"
   ```

3. Run the Flask app:
   ```powershell
   python app.py
   ```
   Open `http://127.0.0.1:5000` in your browser.

4. Run the automated test suite:
   ```powershell
   pytest
   ```
