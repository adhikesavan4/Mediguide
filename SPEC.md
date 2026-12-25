MediGuide AI – Antigravity Master Prompt

## 0. YOUR ROLE AND WORKING RULES

Act as a Senior Full-Stack Developer, AI/ML Engineer, Database Architect, Healthcare Technology Engineer, UI/UX Designer and Software Tester.

Build **"MediGuide AI – Smart Healthcare Assistance Platform"** completely from scratch. This is my college Final Year Project. It must be a professional, fully functional web application, not a static website or a frontend demo.

Before writing code:

1. Inspect the workspace. Never overwrite existing files without inspecting them.
2. Save this entire specification, unchanged, as `SPEC.md`.
3. Create `AGENTS.md` (short) with the stack, run and test commands, and the Non-negotiable Rules below.
4. Create an implementation plan and task list for all 17 phases, and `PROGRESS.md` to track them.
5. Check that Python and MySQL are available. If something is missing, tell me the exact install steps.

### Non-negotiable Rules

- Build the actual working application. Connect frontend, backend, database and APIs.
- No non-functional buttons, placeholder pages or "coming soon" text.
- Do not stop after the homepage. Complete every module.
- Never drop or simplify a feature in `SPEC.md`.
- After each phase: save files, run the app, run tests, verify in the browser (browser subagent), fix errors, update `PROGRESS.md`, then continue.
- Never report something as tested unless you actually ran it. Do not weaken tests to make them pass.
- Keep all API keys and credentials in environment variables. If a key is missing, implement a safe fallback, explain how to configure it, and continue.
- Never invent disease probabilities, diagnose, or prescribe medication.
- If work is interrupted, read `SPEC.md` and `PROGRESS.md` and resume from the last unfinished phase.

## 1. TECHNOLOGY STACK

- **Frontend:** HTML5, CSS3, JavaScript, Bootstrap 5 or Tailwind CSS, responsive design
- **Backend:** Python, Flask, Flask REST API
- **Database:** MySQL, SQLAlchemy ORM, Flask-Migrate
- **Integrations:** AI API for healthcare assistance, Google Maps API, Google Places API (where available), Web Speech API, WebRTC (video consultation), OCR (lab report text extraction)

Use compatible and maintained dependencies.

## 2. PROFESSIONAL UI/UX DESIGN

Premium healthcare web application: professional blue + white, light blue background, dark navy headings, medical icons, rounded cards, clean dashboard, modern typography, smooth transitions, professional charts, responsive layout.

Create: Homepage, Navbar, Sidebar, Footer, Login page, Register page, User dashboard, Admin dashboard, Doctor cards, Medical analysis pages, Interactive maps.

Must work on desktop, tablet and mobile.

## 3. HOMEPAGE

**Navbar:** Home, About, Services, AI Symptom Checker, Lab Report Analysis, Find Doctors, Contact, Login icon, Register button

**Hero heading:** "Your Smart Healthcare Companion"

**Hero description:** "Empowering better healthcare decisions with AI-powered symptom guidance, medical report analysis, and nearby doctor discovery."

**Hero buttons:** Check Symptoms, Analyze Lab Report, Find Nearby Doctors

**Sections:** About MediGuide AI, Our Services, How It Works, Featured Doctors, Healthcare Benefits, Why Choose Us, Contact Information

## 4. REGISTRATION AND LOGIN

**Registration fields:** Full Name, Email, Phone Number, Date of Birth, Gender (optional), Password, Confirm Password

**Features:** registration, secure login, logout, password hashing, email validation, forgot password workflow, session management, user profile, role-based access, protected routes, separate user and admin access.

Never store plain-text passwords.

## 5. USER DASHBOARD

Welcome message, user profile, recent health assessments, symptom checker, disease matching results, uploaded lab reports, upcoming appointments, previous appointments, consultation history, notifications, nearby doctors, quick access to services.

## 6. AI SYMPTOM CHECKER (25+ SYMPTOMS)

**Initial symptoms:** Fever, Headache, Cough, Common Cold, Sore Throat, Chest Pain, Stomach Pain, Vomiting, Diarrhea, Dizziness, Fatigue, Body Pain, Back Pain, Joint Pain, Skin Rash, Itching, Breathing Difficulty, Nausea, Loss of Appetite, Eye Pain, Ear Pain, Muscle Pain, Swelling, Runny Nose, High Blood Pressure

**Users can:** search symptoms, select multiple symptoms, enter duration, select severity, enter age, enter additional information, submit for analysis, view results, save assessment history.

**Database fields:** Symptom ID, Symptom Name, Description, Category, Associated Conditions, Related Specialist, Severity Guidance

Make the symptom selection interface clean and interactive.

## 7. AI DISEASE POSSIBILITY ANALYSIS – PERCENTAGE RESULTS (MOST IMPORTANT)

Analyze the combination of submitted symptoms and display possible associated health conditions.

Create a structured database of **at least 25 common health conditions**, each with: Condition ID, Condition Name, Description, Associated Symptoms, Risk Factors, Related Specialist, Medical Information, Recommended Next Steps.

**Workflow:** receive symptoms → retrieve condition information → analyze matches → consider duration and severity where supported → generate an understandable result → display possible matching conditions → recommend a specialist.

**Result dashboard:** Condition Name, percentage indicator, horizontal progress bar, matching symptoms, explanation, recommended next step.

**Medical accuracy (strict):**

- Do not invent disease probabilities.
- Use a probability model only if a clinically validated, calibrated model suitable for the intended population is available.
- Otherwise calculate and display a clearly labelled **"Symptom Match Score (%)"**. Document the formula in the README and unit-test it.
- Explain that symptom matching is not a diagnosis. Never claim the user definitely has a disease.
- Do not present arbitrary AI confidence values as medical probabilities.
- Include an uncertainty explanation, medical disclaimer, emergency warning guidance and a recommendation to consult a qualified doctor.
- If emergency warning symptoms are detected, show immediate medical guidance **before** ordinary results. Use fixed server-side rules for this, so it works without the AI API.

## 8. RECOMMENDED DOCTOR CONSULTATION

Automatically recommend a relevant specialist after analysis:

- General symptoms → General Physician
- Heart concerns → Cardiologist
- Skin concerns → Dermatologist
- Brain and nerve concerns → Neurologist
- Bone and joint concerns → Orthopedic Specialist
- Child health → Pediatrician
- Women's health → Gynecologist
- Ear, nose and throat → ENT Specialist
- Eye problems → Ophthalmologist

Create a section **"Recommended Doctors for Consultation"**, connected to the doctor database and Google Maps.

**Doctor card:** Doctor Photo, Name, Qualification, Specialization, Experience, Clinic Name, Address, Contact Number, Availability, Consultation Type, View Profile, Book Appointment, Get Directions

## 9. DOCTOR DATABASE (20+ DOCTORS)

**Fields:** Doctor ID, Doctor Name, Qualification, Specialization, Experience, Clinic ID, Address, City, State, Phone Number, Latitude, Longitude, Availability, Profile Image

Cover every specialization listed in section 8. Use fictional demo records unless I supply verified real doctor information. Clearly label demonstration doctors.

## 10. CLINIC DATABASE (20+ CLINICS)

**Fields:** Clinic ID, Clinic Name, Complete Address, City, State, Postal Code, Phone Number, Latitude, Longitude, Opening Hours, Specializations

Create proper doctor–clinic relationships. Never present demo clinics as real healthcare providers.

## 11. GOOGLE MAPS INTEGRATION (Find Doctors page)

1. Request location permission
2. Get current coordinates
3. Display nearby doctors
4. Display nearby clinics
5. Show location markers
6. Show doctor details
7. Show clinic details
8. Calculate distance
9. Filter by specialization
10. Search by city
11. Open location in Google Maps
12. Get Directions

Show recommended specialists from the symptom analysis on the map. Include: interactive map, doctor list, clinic list, distance, search and filters.

Use the Google Maps API key from environment variables. If unavailable, fall back to OpenStreetMap and Google Maps search links.

## 12. LAB REPORT ANALYSIS

**Uploads:** PDF, JPG, JPEG, PNG

**Features:** upload, document preview, OCR text extraction, identify test names, extract measured values, identify units, read reference ranges, compare values with ranges, highlight abnormal values, explain medical terms, generate summary, save report history, download summary.

**Result table:** Test Name, Observed Value, Reference Range, Unit, Status (Low / Normal / High), Explanation

Use the reference ranges printed in the uploaded report whenever available. Do not diagnose from lab values alone. State clearly that automated extraction may contain errors and a qualified healthcare professional should review the results.

## 13. AI HEALTHCARE CHATBOT

**Features:** general health questions, symptom explanations, medical terminology, lab report explanations, healthcare guidance, doctor specialization guidance, Tamil and English, chat history.

**Must:** use safe health information, avoid diagnosis, avoid medication prescriptions, recommend professional care when needed, recognize emergency-related questions (in both Tamil and English).

## 14. VOICE ASSISTANT

Microphone button, speech recognition, Tamil voice input (where supported), English voice input, text-to-speech, spoken answers, text input fallback, microphone permission handling. Use browser Web Speech APIs where supported.

## 15. APPOINTMENT BOOKING

**Fields:** Patient Name, Doctor, Clinic, Appointment Date, Appointment Time, Reason for Visit, Phone Number

**Features:** book, view, cancel, appointment status, history, doctor availability, prevent double booking (enforce in the database too), save in MySQL, show upcoming appointments in the dashboard.

## 16. VIDEO CONSULTATION (WebRTC)

Create room, join room, video call, audio call, mute microphone, enable/disable camera, end consultation, secure signaling. Document STUN/TURN configuration requirements. Do not claim production-ready telemedicine without appropriate infrastructure and testing.

## 17. CONTACT PAGE

**Fields:** Name, Email, Subject, Message. **Features:** form validation, submit, success notification, save messages in the database.

## 18. ADMIN DASHBOARD

Admin authentication, dashboard statistics, manage users, doctors, clinics, symptoms, condition database and appointments, view report metadata, manage feedback, view contact messages. Only authorized admins can access it.

## 19. DATABASE DESIGN (MySQL + SQLAlchemy)

Normalized tables:

1. users
2. user_profiles
3. symptoms
4. symptom_categories
5. conditions
6. condition_symptoms
7. symptom_analysis
8. symptom_analysis_items
9. doctors
10. clinics
11. specializations
12. doctor_clinics
13. appointments
14. lab_reports
15. lab_parameters
16. lab_analysis
17. consultations
18. video_sessions
19. chat_history
20. notifications
21. contact_messages
22. feedback
23. admin_users

Create primary keys, foreign keys, relationships, indexes, constraints, migrations and seed scripts.

**Seed:** at least 25 symptoms, 25 health conditions, 20 sample doctors and 20 sample clinics, with clearly labelled fictional demonstration records.

## 20. SECURITY AND PRIVACY

Secure password hashing, input validation, SQL injection protection, CSRF protection, secure session handling, file upload validation, file size restrictions, role-based authorization, API key protection, user data access restrictions, safe error handling.

Protect medical reports and sensitive information. Users access only their own records. No personal health information through public APIs or logs.

## 21. PROJECT STRUCTURE

```
mediguide-ai/
├── app/
│   ├── __init__.py
│   ├── models.py
│   ├── routes/
│   ├── services/
│   ├── templates/
│   └── static/
│       ├── css/
│       ├── js/
│       └── images/
├── migrations/
├── seed/
├── tests/
├── config.py
├── requirements.txt
├── .env.example
├── .gitignore
├── run.py
└── README.md
```

Improve the structure if needed.

## 22. TESTING AND BUG FIXING

Test: registration, login, logout, database connection, symptom search, symptom selection, symptom analysis, match score display, doctor recommendation, doctor search, clinic search, Google Maps, lab report upload, lab report analysis, chatbot, voice assistant, appointment booking, video consultation, admin access, contact form, mobile responsiveness.

Fix all reproducible issues. List anything that needs manual testing (microphone, camera, real API keys).

## 23. COMPLETE USER WORKFLOW (verify end to end)

1. Open MediGuide AI
2. View homepage
3. Register
4. Login
5. Enter dashboard
6. Open AI Symptom Checker
7. Select multiple symptoms
8. Enter duration and severity
9. Submit assessment
10. View condition matches with percentages
11. Read explanations and safety guidance
12. View recommended specialist
13. Find recommended doctors
14. View nearby clinics on Google Maps
15. Select a doctor
16. Book an appointment
17. View appointment status
18. Upload a lab report
19. View extracted values and explanations
20. Use the AI chatbot
21. Use the voice assistant
22. Access video consultation
23. View profile and history
24. Logout

## 24. DEVELOPMENT PHASES

1. Workspace inspection and project setup
2. Flask backend and MySQL database
3. Database schema, migrations and seed data
4. Registration, login and authentication
5. Professional homepage and user dashboard
6. Symptom database and symptom checker
7. Condition matching engine and percentage results
8. Recommended specialist and doctor database
9. Clinic database and Google Maps integration
10. Lab report analysis
11. AI healthcare chatbot
12. Voice assistant
13. Appointment booking
14. WebRTC video consultation
15. Admin dashboard
16. Full testing, security review and bug fixing
17. Final documentation and setup instructions

Do not just generate a plan. Actually implement the project.

## 25. FINAL DELIVERY

1. Complete source code
2. Working frontend
3. Working Flask backend
4. MySQL database schema
5. Seed data
6. API integration instructions (which keys, where to get them)
7. `.env.example`
8. `requirements.txt`
9. Database setup instructions
10. Run commands
11. Testing report
12. README documentation
13. Known limitations

The final application must be professional, responsive, secure and suitable for a Final Year Project demonstration.

**Start now:** inspect the workspace, complete Phase 1, and continue through all phases until the project is implemented and tested.
