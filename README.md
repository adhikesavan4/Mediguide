# MediGuide AI — Smart Healthcare Assistance Platform

**MediGuide AI** is a full-stack college Final Year Project built with **Python Flask**, **SQLAlchemy ORM**, **Flask-Migrate**, **MySQL-compatible schema**, and a responsive **Bootstrap 5 + Chart.js + Leaflet/Google Maps + Web Speech API + WebRTC** frontend.

> **Medical Disclaimer:** MediGuide AI provides educational health guidance only. Symptom matching and automated lab report analysis are **NOT** a medical diagnosis, do **NOT** compute clinical disease probabilities, and do **NOT** prescribe medication. Always consult a qualified healthcare professional. All doctor and clinic records included in the seed data are **fictional demonstration records**.

---

## Key Features

- **Professional Responsive UI:** Navy/blue/white healthcare design across Homepage, Navbar, Dashboard Sidebar, Footer, Auth pages, User Dashboard, Admin Dashboard, Doctor cards, Medical Analysis pages, and Interactive Maps.
- **Secure Authentication & RBAC:** Registration (with phone, DOB, optional gender), PBKDF2-SHA256 password hashing, login/logout, CSRF protection, email validation, working forgot/reset password token workflow, profile management, and strict user vs. admin access control.
- **AI Symptom Checker (30 Symptoms) & Matching Engine (28 Conditions):** Interactive search/category filter, multi-select, duration, severity, age, notes, fixed server-side **emergency red-flag rules displayed FIRST** (no external AI API required), transparent **Symptom Match Score (%)** with horizontal progress bars & Chart.js visualization, and persistent assessment history.
- **Automatic Specialist Routing & Demo Directory:** Maps results across all 9 specializations (General Physician, Cardiologist, Dermatologist, Neurologist, Orthopedic Specialist, Pediatrician, Gynecologist, ENT Specialist, Ophthalmologist), backed by **24 clearly labeled fictional demo doctors** and **22 fictional demo clinics**.
- **Interactive Maps (Find Doctors):** Supports **Google Maps JavaScript API** when `GOOGLE_MAPS_API_KEY` is set, with automatic **Leaflet + OpenStreetMap fallback** and Google Maps search/directions links. Includes browser geolocation, Haversine distance calculation, specialization filter, city search, and doctor/clinic popups.
- **Lab Report Analysis:** Upload PDF, JPG, JPEG, or PNG (max 10 MB, extension + magic-byte validation). Extracts text via `pypdf` (PDF) and optional `pytesseract` (images), parses test names/values/units/printed reference ranges (falling back to 18 standard ranges when printed ranges are absent), highlights Low/Normal/High markers, previews documents privately, and downloads `.txt` summaries.
- **Bilingual AI Healthcare Chatbot & Voice Assistant:** English & **Tamil (தமிழ்)** support, deterministic emergency keyword detection in **both** languages, prescription refusal rules, optional Gemini/OpenAI integration with safe built-in guidance fallback, browser **Web Speech API** STT/TTS, mic permission handling, text fallback, and saved chat history.
- **Appointment Booking & Double-Booking Prevention:** Book/view/cancel appointments with dynamic slot availability API. Prevents double booking **at the database level** using a portable unique `active_slot_key` column (`doctor_id:clinic_id:date:time` while active, `NULL` when cancelled to release the slot on both MySQL and SQLite).
- **WebRTC Video Consultation:** Room creation/joining, audio/video modes, mic mute, camera toggle, end consultation, and secure CSRF-protected polling signaling API (`video_sessions` + `video_signals`).
- **Admin Dashboard:** Role-protected stats + chart, manage users (activate/deactivate), doctors, clinics, symptoms, conditions, appointments, contact messages, feedback, and privacy-safe lab report metadata (raw medical text intentionally excluded).

---

## Project Structure

```text
mediguide.mini/
├── app/
│   ├── __init__.py          # App factory, blueprints, security headers, error handlers
│   ├── extensions.py        # SQLAlchemy, Migrate, LoginManager, CSRFProtect
│   ├── models.py            # All 23 required tables + password_reset_tokens + video_signals
│   ├── routes/              # main, auth, symptoms, doctors, labs, assistant, appointments, admin
│   ├── services/            # security, symptom_engine, geo_service, lab_service, chatbot_service
│   ├── templates/           # Responsive Jinja2 templates + admin/ + auth/
│   └── static/              # css/styles.css, js/app.js, images/doctor-placeholder.svg
├── migrations/              # Flask-Migrate / Alembic migrations
├── seed/seed_data.py        # Idempotent seed script (30 symptoms, 28 conditions, 24 doctors, 22 clinics)
├── tests/                   # pytest unit & integration tests
├── config.py
├── run.py
├── requirements.txt
├── .env.example
├── .gitignore
├── SPEC.md
├── AGENTS.md
├── PROGRESS.md
└── README.md
```

---

## Symptom Match Score (%) Formula

MediGuide AI **never** invents disease probabilities. Instead, it computes a deterministic overlap indicator labeled **Symptom Match Score (%)**:

For each condition `C` with linked symptoms `L_C` (primary symptoms carry weight `2.0`, secondary symptoms `1.0`–`1.8`) and user-selected symptom set `S`:

```text
coverage         = sum(w(s) for s in S ∩ L_C) / sum(w(s) for s in L_C)
precision        = |S ∩ L_C| / |S|
base_score       = (0.65 * coverage + 0.35 * precision) * 100
severity_factor  = 0.95 (mild on severe/urgent condition) | 1.00 (moderate) | 1.06 (severe w/ >=2 or primary match)
duration_factor  = 0.98 (1 day) | 1.00 (2–13 days) | 1.03 (14+ days on moderate/severe) | 1.02 (30+ days)
match_score      = round(clamp(base_score * severity_factor * duration_factor, 5.0, 96.0), 1)
```

- Always clamped to `[5.0, 96.0]` — **never `100%`**, reflecting that symptom overlap cannot confirm a diagnosis.
- Unit-tested in [tests/test_symptom_engine.py](tests/test_symptom_engine.py).
- Fixed server-side emergency red-flag rules (`evaluate_emergency_rules`) execute **before** ordinary scoring and display immediate emergency guidance regardless of AI API availability.

---

## Database Setup (MySQL Primary + SQLite Local Fallback)

### 23+ Normalized Tables
`users`, `user_profiles`, `symptoms`, `symptom_categories`, `conditions`, `condition_symptoms`, `symptom_analysis`, `symptom_analysis_items`, `doctors`, `clinics`, `specializations`, `doctor_clinics`, `appointments`, `lab_reports`, `lab_parameters`, `lab_analysis`, `consultations`, `video_sessions`, `chat_history`, `notifications`, `contact_messages`, `feedback`, `admin_users` (plus supporting `password_reset_tokens` and `video_signals`).

### Option A: Connect to MySQL (Recommended for Final Submission)

MySQL was **not detected** on this Windows workstation during initial setup. Install it with either option:

1. **Using `winget` (PowerShell as Administrator):**
   ```powershell
   winget install Oracle.MySQL
   ```
   Or download **MySQL Community Server** / **XAMPP** from https://dev.mysql.com/downloads/installer/ (or https://www.apachefriends.org/).
2. **Create the database and user in MySQL Shell / Workbench:**
   ```sql
   CREATE DATABASE mediguide_ai CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
   ```
3. **Copy `.env.example` to `.env` and set `DATABASE_URL`:**
   ```env
   DATABASE_URL=mysql+pymysql://root:YOUR_MYSQL_PASSWORD@127.0.0.1:3306/mediguide_ai
   ```
4. **Run migrations & seed:**
   ```powershell
   .\.venv\Scripts\Activate.ps1
   $env:FLASK_APP="run.py"
   flask db upgrade
   python seed/seed_data.py
   ```

### Option B: Local SQLite Fallback (Zero Setup)
If `DATABASE_URL` is left blank in `.env`, the app automatically uses `instance/mediguide.db` with foreign-key enforcement (`PRAGMA foreign_keys=ON`). This is already migrated and seeded locally so you can run the app immediately.

---

## Quick Start & Run Commands

```powershell
# 1. Create & activate virtual environment (already created as .venv)
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# 2. Install dependencies
pip install -r requirements.txt

# 3. Configure environment
Copy-Item .env.example .env

# 4. Migrate & seed database
$env:FLASK_APP="run.py"
flask db upgrade
python seed/seed_data.py

# 5. Start the development server
python run.py
# Visit http://127.0.0.1:5000

# 6. Run automated tests
pytest -v
```

### Demo Evaluation Accounts (Change before any real deployment)
- **Demo Patient:** `patient@mediguide.demo` / `Patient@Demo2026!`
- **Demo Admin:** `admin@mediguide.demo` / `Admin@Demo2026!`

---

## API & Optional Tool Integration Guide

All secrets live in `.env` (never committed to git). Every integration has a safe built-in fallback if unconfigured.

| Integration | Env Variable(s) | Where to Obtain | Fallback When Missing |
|---|---|---|---|
| **AI Healthcare Chatbot** | `AI_API_PROVIDER=gemini` (or `openai`), `AI_API_KEY`, `AI_MODEL` | Google AI Studio (https://aistudio.google.com/apikey) or OpenAI Platform (https://platform.openai.com/api-keys) | Safe built-in English & Tamil rule-based assistant with emergency detection & prescription refusal |
| **Google Maps & Places** | `GOOGLE_MAPS_API_KEY`, `GOOGLE_PLACES_API_KEY` | Google Cloud Console → APIs & Services → Enable Maps JavaScript API | Interactive **Leaflet + OpenStreetMap** map + Google Maps search & directions URLs |
| **Tesseract OCR (Images)** | `TESSERACT_CMD` | Windows: `winget install UB-Mannheim.TesseractOCR` (default path `C:\Program Files\Tesseract-OCR\tesseract.exe`) | PDF text extraction works via `pypdf`; image files are previewed with OCR setup notice |
| **WebRTC STUN/TURN** | `STUN_SERVERS`, `TURN_SERVER_URL`, `TURN_USERNAME`, `TURN_CREDENTIAL` | Managed TURN (e.g., Metered, Twilio NTS, Xirsys) or self-hosted `coturn` | Uses public Google STUN (`stun:stun.l.google.com:19302`) for basic P2P demos |

### Production STUN/TURN Notes for WebRTC
Public STUN alone works on many home/campus networks, but symmetric NATs and corporate firewalls require a **TURN relay server** over TLS (`turns:`) plus **HTTPS** for `getUserMedia()` access outside `localhost`.

---

## Testing Report

### Automated Tests (`pytest -v`)
- **Result:** `17 passed in 4.42s` (Python 3.15.1, SQLite in-memory with FK enforcement enabled)
- Covered:
  - Seed counts (≥25 symptoms, ≥25 conditions, ≥20 doctors, ≥20 clinics, 9 specializations) and `/health`
  - All public pages + Contact form validation & DB persistence
  - Registration, PBKDF2 password hashing, login, logout, wrong-password rejection, protected route redirects
  - Symptom search API, multi-symptom analysis, Symptom Match Score formula bounds & monotonicity, server-side emergency rules (English & Tamil) rendered **before** ordinary results
  - Doctor & clinic APIs with specialization/city filtering and Haversine distance sorting
  - Lab report upload validation (invalid extensions & spoofed magic bytes rejected), real PDF text extraction with printed reference range priority, Low/Normal/High tagging, summary download, and owner-only 403 privacy enforcement
  - Chatbot English/Tamil responses, EN/TA emergency detection, and prescription refusal
  - Appointment booking, **database-level double-booking rejection (HTTP 409)**, and slot release upon cancellation
  - WebRTC room creation, signaling POST/GET, and session ending
  - Admin RBAC (regular user gets 403 on `/admin/`, admin accesses all 9 management views)

### Live Server HTTP E2E Smoke Verification
- Verified against the live server at `http://127.0.0.1:5000` (`smoke_test.py`): Homepage, security headers (`X-Content-Type-Options`, `X-Frame-Options`), About/Services/Contact/Find Doctors, demo user login, dashboard, symptom checker + results + specialist recommendations, Leaflet/OpenStreetMap clinic filter, appointment book + cancel, lab report upload page, bilingual English & Tamil chatbot API, WebRTC video room creation, profile, logout, and all 9 admin dashboard pages.
- **Note:** Visual Chrome DevTools browser verification could not be executed in this session because the `chrome_devtools` MCP server was not connected. Please open `http://127.0.0.1:5000` in Chrome/Edge to perform final visual & mobile responsiveness checks.

---

## Items Requiring Manual Testing & Known Limitations

- **Hardware Devices:** Live microphone speech recognition (English `en-IN` and Tamil `ta-IN`), speaker TTS playback, and dual-device WebRTC camera/audio calls require manual testing on a physical device with mic/camera permissions.
- **External API Keys:** Live Gemini/OpenAI responses, Google Maps JS tiles, and Google Places API lookups require supplying valid API keys in `.env`.
- **MySQL Runtime Verification:** The SQLAlchemy schema, InnoDB engine flags, string lengths, unique `active_slot_key`, and Alembic migration are MySQL-compatible, but live MySQL execution could not be run in this environment because MySQL is not installed locally.
- **Image OCR:** Scanned images and image-only PDFs require installing Tesseract OCR and configuring `TESSERACT_CMD`.
- **Email Delivery:** The Forgot Password workflow generates and validates real expiring hashed tokens in the DB, displaying the demo reset link directly on-screen since SMTP is not configured locally.
- **Telemedicine Scope:** Video consultation is an academic prototype using HTTP polling signaling; it is **not** HIPAA/DISHA-compliant production telemedicine infrastructure.
- **Demo Data:** All 24 doctors and 22 clinics are fictional demonstration records.
