# AGENTS.md — MediGuide AI

## Stack
- **Frontend:** HTML5, CSS3, JavaScript, Bootstrap 5, Chart.js, Leaflet (OpenStreetMap fallback) / Google Maps JS API
- **Backend:** Python 3, Flask, Flask REST API, Flask-Login, Flask-WTF (CSRF)
- **Database:** MySQL (`mysql+pymysql://...`) with SQLAlchemy ORM & Flask-Migrate (SQLite fallback available locally when MySQL is not installed)
- **Integrations:** AI API (optional, safe rule-based fallback), Google Maps / Places API (Leaflet/OSM fallback), Web Speech API, WebRTC (secure server-relayed signaling), OCR (pypdf + pytesseract with safe fallback)

## Run & Test Commands
```powershell
# Activate venv
.\.venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt

# Apply migrations & seed data
$env:FLASK_APP="run.py"
flask db upgrade
python seed/seed_data.py

# Run development server
python run.py

# Run test suite
pytest -v
```

## Non-negotiable Rules
- Build the actual working application connecting frontend, backend, database, and APIs.
- No non-functional buttons, placeholder pages, or "coming soon" text.
- Do not drop or simplify any feature in `SPEC.md`.
- After each phase: save files, run the app, run tests, verify in the browser, fix errors, update `PROGRESS.md`.
- Never report something as tested unless actually run. Do not weaken tests to pass.
- Keep all API keys and credentials in environment variables with safe fallbacks when missing.
- Never invent disease probabilities, diagnose, or prescribe medication. Always label symptom analysis as **Symptom Match Score (%)** with deterministic server-side emergency red-flag rules first.
- Clearly label demo doctors and demo clinics as fictional demonstration records.
- Resume from `SPEC.md` and `PROGRESS.md` if interrupted.
