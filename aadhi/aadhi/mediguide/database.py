"""SQLite database initialization and sample educational data seeding."""

import sqlite3
from pathlib import Path
from typing import Optional
from werkzeug.security import generate_password_hash


SCHEMA_SQL = """
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS Users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    full_name TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    phone TEXT DEFAULT '',
    age INTEGER,
    gender TEXT DEFAULT '',
    blood_group TEXT DEFAULT '',
    city TEXT DEFAULT '',
    allergies TEXT DEFAULT '',
    medical_notes TEXT DEFAULT '',
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS Symptoms (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    category TEXT NOT NULL,
    description TEXT NOT NULL,
    severity_level TEXT NOT NULL DEFAULT 'Mild-Moderate',
    is_emergency_flag INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS Health_Information (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    condition_name TEXT NOT NULL UNIQUE,
    category TEXT NOT NULL,
    summary TEXT NOT NULL,
    related_symptoms TEXT NOT NULL,
    matched_keywords TEXT NOT NULL,
    when_to_see_doctor TEXT NOT NULL,
    self_care_tips TEXT NOT NULL,
    recommended_specialist TEXT NOT NULL DEFAULT 'General Physician',
    disclaimer TEXT NOT NULL,
    is_sample INTEGER NOT NULL DEFAULT 1
);

CREATE TABLE IF NOT EXISTS Lab_Reports (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    file_name TEXT NOT NULL,
    report_title TEXT NOT NULL,
    raw_text TEXT NOT NULL,
    extracted_results_json TEXT NOT NULL,
    summary_notes TEXT NOT NULL,
    has_abnormal INTEGER NOT NULL DEFAULT 0,
    uploaded_at TEXT NOT NULL DEFAULT (datetime('now')),
    FOREIGN KEY (user_id) REFERENCES Users(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS Doctors (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    specialization TEXT NOT NULL,
    hospital_clinic TEXT NOT NULL,
    address TEXT NOT NULL,
    city TEXT NOT NULL,
    phone TEXT NOT NULL,
    email TEXT NOT NULL,
    consultation_modes TEXT NOT NULL,
    available_days TEXT NOT NULL,
    timings TEXT NOT NULL,
    latitude REAL NOT NULL,
    longitude REAL NOT NULL,
    is_sample_data INTEGER NOT NULL DEFAULT 1
);

CREATE TABLE IF NOT EXISTS Appointments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    doctor_id INTEGER NOT NULL,
    clinic_name TEXT NOT NULL,
    clinic_address TEXT NOT NULL,
    preferred_date TEXT NOT NULL,
    preferred_time TEXT NOT NULL,
    reason TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'Requested (Demo)',
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    FOREIGN KEY (user_id) REFERENCES Users(id) ON DELETE CASCADE,
    FOREIGN KEY (doctor_id) REFERENCES Doctors(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS Consultations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    doctor_id INTEGER NOT NULL,
    preferred_date TEXT NOT NULL,
    preferred_slot TEXT NOT NULL,
    symptoms_summary TEXT NOT NULL,
    consultation_type TEXT NOT NULL DEFAULT 'Online Video (Placeholder)',
    status TEXT NOT NULL DEFAULT 'Pending Review (Demo)',
    meeting_room_code TEXT NOT NULL,
    notes TEXT DEFAULT '',
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    FOREIGN KEY (user_id) REFERENCES Users(id) ON DELETE CASCADE,
    FOREIGN KEY (doctor_id) REFERENCES Doctors(id) ON DELETE CASCADE
);
"""


SEED_SYMPTOMS = [
    ("Fever", "General", "Elevated body temperature above normal range (typically > 38°C / 100.4°F).", "Moderate", 0),
    ("Fatigue", "General", "Persistent tiredness, low energy, or lack of stamina.", "Mild-Moderate", 0),
    ("Chills", "General", "Feeling cold or shivering, often accompanying a fever.", "Mild-Moderate", 0),
    ("Cough", "Respiratory", "Dry or productive cough clearing airways or throat.", "Mild-Moderate", 0),
    ("Sore Throat", "Respiratory", "Pain, scratchiness, or irritation of the throat.", "Mild", 0),
    ("Runny or Stuffy Nose", "Respiratory", "Nasal congestion or discharge.", "Mild", 0),
    ("Shortness of Breath", "Respiratory", "Difficulty breathing or feeling breathless.", "High", 1),
    ("Chest Pain or Pressure", "Cardiovascular", "Discomfort, tightness, or pain in the chest area.", "High", 1),
    ("Headache", "Neurological", "Pain or pressure in the head, temples, or forehead.", "Mild-Moderate", 0),
    ("Dizziness", "Neurological", "Feeling lightheaded, unsteady, or woozy.", "Moderate", 0),
    ("Nausea", "Digestive", "Stomach uneasiness or feeling the urge to vomit.", "Mild-Moderate", 0),
    ("Abdominal Pain", "Digestive", "Cramping, aching, or discomfort in the stomach area.", "Moderate", 0),
    ("Diarrhea", "Digestive", "Frequent loose or watery bowel movements.", "Moderate", 0),
    ("Body Aches", "Musculoskeletal", "Generalized muscle soreness or joint discomfort.", "Mild-Moderate", 0),
    ("Skin Rash", "Dermatological", "Redness, bumps, itching, or irritation on the skin.", "Mild-Moderate", 0),
    ("Frequent Urination", "Urinary", "Needing to urinate more often than usual.", "Mild-Moderate", 0),
    ("Excessive Thirst", "Metabolic", "Feeling unusually thirsty despite drinking fluids.", "Moderate", 0),
    ("Loss of Taste or Smell", "Neurological", "Reduced or absent ability to smell or taste.", "Mild-Moderate", 0),
]


EDUCATIONAL_DISCLAIMER = (
    "Educational Prototype Notice: This information is for general educational understanding only "
    "and is NOT a medical diagnosis. Always consult a qualified healthcare professional."
)


SEED_HEALTH_INFO = [
    (
        "Common Viral Upper Respiratory Infection (Common Cold)",
        "Respiratory",
        "A mild viral infection affecting the nose and throat. It commonly resolves with rest and hydration.",
        "Runny or Stuffy Nose,Sore Throat,Cough,Headache,Fatigue",
        "cold,sneezing,runny nose,stuffy nose,nasal congestion,sore throat,cough,scratchy throat",
        "Consult a doctor if symptoms last more than 10 days, fever exceeds 39°C (102.2°F), or breathing becomes difficult.",
        "Rest adequately, drink warm fluids, use saline nasal sprays, and wash hands frequently.",
        "General Physician",
        EDUCATIONAL_DISCLAIMER,
        1,
    ),
    (
        "Seasonal Influenza-Like Illness",
        "Respiratory / Systemic",
        "An acute respiratory illness often marked by sudden fever, body aches, fatigue, and cough.",
        "Fever,Chills,Body Aches,Fatigue,Cough,Headache,Sore Throat",
        "flu,influenza,fever,chills,body aches,muscle pain,fatigue,cough,weakness",
        "Seek prompt medical advice if you have high persistent fever, shortness of breath, chest pain, or belong to a high-risk group.",
        "Stay hydrated, rest at home, monitor temperature, and discuss appropriate symptom relief with a clinician or pharmacist.",
        "General Physician",
        EDUCATIONAL_DISCLAIMER,
        1,
    ),
    (
        "Tension-Type Headache or Dehydration Strain",
        "Neurological / General",
        "Common headache characterized by mild to moderate dull pressure around the forehead or temples, sometimes linked to stress, screen fatigue, or dehydration.",
        "Headache,Fatigue,Dizziness",
        "headache,migraine,head pain,stress,dehydration,screen strain,dizziness,lightheaded",
        "Seek immediate medical care for sudden severe 'thunderclap' headache, confusion, vision changes, stiff neck, or weakness.",
        "Hydrate with water, rest in a quiet dimly lit room, take regular breaks from screens, and track headache triggers.",
        "General Physician",
        EDUCATIONAL_DISCLAIMER,
        1,
    ),
    (
        "Acute Gastroenteritis / Stomach Upset",
        "Digestive",
        "Irritation or infection of the digestive tract often causing nausea, stomach cramps, and loose stools.",
        "Nausea,Abdominal Pain,Diarrhea,Fever,Fatigue",
        "stomach ache,abdominal pain,nausea,vomiting,diarrhea,loose stool,food poisoning,cramp",
        "See a doctor promptly if you notice signs of dehydration, severe abdominal pain, persistent vomiting, blood in stool, or fever over 38.5°C.",
        "Sip oral rehydration solution (ORS) or clear fluids frequently, eat bland foods when tolerated, and avoid greasy or spicy meals.",
        "Gastroenterologist",
        EDUCATIONAL_DISCLAIMER,
        1,
    ),
    (
        "Allergic Rhinitis or Mild Skin Allergy",
        "Allergy / Immunology",
        "An immune response to environmental triggers (pollen, dust, pet dander) or contact irritants causing nasal symptoms or localized rash.",
        "Runny or Stuffy Nose,Skin Rash,Sore Throat,Fatigue",
        "allergy,allergic,rash,itching,itchy,hives,sneezing,runny nose,pollen,dust",
        "Seek emergency care immediately if rash or swelling involves the lips, tongue, face, or is paired with trouble breathing.",
        "Identify and reduce exposure to suspected triggers, keep living spaces dust-free, and consult a doctor or dermatologist for safe options.",
        "Dermatologist",
        EDUCATIONAL_DISCLAIMER,
        1,
    ),
    (
        "Possible Metabolic / Hydration Imbalance (Educational Check)",
        "Metabolic",
        "Persistent fatigue paired with increased thirst or frequent urination can be associated with hydration status or blood sugar regulation.",
        "Fatigue,Excessive Thirst,Frequent Urination,Dizziness",
        "thirst,frequent urination,pee often,fatigue,tired,blood sugar,diabetes,glucose",
        "Schedule a consultation with a doctor for proper fasting blood glucose and HbA1c laboratory testing.",
        "Maintain balanced nutrition, stay hydrated with plain water, and keep a log of symptoms to share with your physician.",
        "Endocrinologist",
        EDUCATIONAL_DISCLAIMER,
        1,
    ),
    (
        "Possible Cardiopulmonary Warning Signs",
        "Urgent Evaluation Needed",
        "Symptoms such as chest pain/pressure or shortness of breath require timely medical evaluation to rule out serious heart or lung conditions.",
        "Chest Pain or Pressure,Shortness of Breath,Dizziness,Fatigue",
        "chest pain,chest tightness,shortness of breath,breathless,difficulty breathing,palpitations,fainting",
        "SEEK URGENT / EMERGENCY MEDICAL ATTENTION IMMEDIATELY if chest pain spreads to the arm/jaw/back or occurs with sweating, dizziness, or breathlessness.",
        "Do not ignore chest discomfort or breathing difficulty. Stop physical exertion and contact emergency medical services or a qualified doctor right away.",
        "Cardiologist",
        EDUCATIONAL_DISCLAIMER,
        1,
    ),
]


SEED_DOCTORS = [
    (
        "Dr. A. Sharma (Sample Profile)",
        "General Physician",
        "Sample Community Health Clinic",
        "101 Wellness Avenue, Indiranagar (Sample Address)",
        "Bengaluru",
        "+91-000-010-1001",
        "sample.sharma@mediguide.demo",
        "Online & Offline",
        "Mon - Sat",
        "09:30 AM - 01:30 PM, 04:30 PM - 07:30 PM",
        12.9716,
        77.5946,
        1,
    ),
    (
        "Dr. M. Nair (Sample Profile)",
        "Cardiologist",
        "Demo Heart & Wellness Center",
        "204 Care Plaza, MG Road (Sample Address)",
        "Bengaluru",
        "+91-000-010-1002",
        "sample.nair@mediguide.demo",
        "Online & Offline",
        "Mon - Fri",
        "10:00 AM - 04:00 PM",
        12.9756,
        77.6066,
        1,
    ),
    (
        "Dr. R. Patel (Sample Profile)",
        "Dermatologist",
        "Prototype Skin & Allergy Clinic",
        "45 Sunshine Road, Bandra West (Sample Address)",
        "Mumbai",
        "+91-000-010-1003",
        "sample.patel@mediguide.demo",
        "Online & Offline",
        "Tue - Sun",
        "11:00 AM - 06:00 PM",
        19.0596,
        72.8295,
        1,
    ),
    (
        "Dr. S. Iyer (Sample Profile)",
        "Endocrinologist",
        "Demo Metabolic Care Hospital",
        "88 Green Park Lane (Sample Address)",
        "Delhi",
        "+91-000-010-1004",
        "sample.iyer@mediguide.demo",
        "Online",
        "Mon - Fri",
        "09:00 AM - 02:00 PM",
        28.5597,
        77.2069,
        1,
    ),
    (
        "Dr. K. Verma (Sample Profile)",
        "Gastroenterologist",
        "Sample Digestive Health Institute",
        "12 Riverfront Boulevard, Anna Nagar (Sample Address)",
        "Chennai",
        "+91-000-010-1005",
        "sample.verma@mediguide.demo",
        "Offline",
        "Mon - Sat",
        "10:30 AM - 05:00 PM",
        13.0850,
        80.2101,
        1,
    ),
    (
        "Dr. E. Carter (Sample Profile)",
        "Pediatrician",
        "Demo Family Care Hospital",
        "310 Maple Street, Jubilee Hills (Sample Address)",
        "Hyderabad",
        "+91-000-010-1006",
        "sample.carter@mediguide.demo",
        "Online & Offline",
        "Mon - Sat",
        "09:00 AM - 06:00 PM",
        17.4326,
        78.4071,
        1,
    ),
]


def get_db_connection(db_path: str) -> sqlite3.Connection:
    """Create a SQLite connection with Row factory and foreign keys enabled."""
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def init_db(db_path: str, seed_demo_user: bool = True) -> None:
    """Initialize all 7 required tables and populate educational sample records."""
    Path(db_path).parent.mkdir(parents=True, exist_ok=True)
    conn = get_db_connection(db_path)
    try:
        conn.executescript(SCHEMA_SQL)

        if conn.execute("SELECT COUNT(*) FROM Symptoms").fetchone()[0] == 0:
            conn.executemany(
                """
                INSERT INTO Symptoms (name, category, description, severity_level, is_emergency_flag)
                VALUES (?, ?, ?, ?, ?)
                """,
                SEED_SYMPTOMS,
            )

        if conn.execute("SELECT COUNT(*) FROM Health_Information").fetchone()[0] == 0:
            conn.executemany(
                """
                INSERT INTO Health_Information (
                    condition_name, category, summary, related_symptoms, matched_keywords,
                    when_to_see_doctor, self_care_tips, recommended_specialist, disclaimer, is_sample
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                SEED_HEALTH_INFO,
            )

        if conn.execute("SELECT COUNT(*) FROM Doctors").fetchone()[0] == 0:
            conn.executemany(
                """
                INSERT INTO Doctors (
                    name, specialization, hospital_clinic, address, city, phone, email,
                    consultation_modes, available_days, timings, latitude, longitude, is_sample_data
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                SEED_DOCTORS,
            )

        if seed_demo_user and conn.execute("SELECT COUNT(*) FROM Users").fetchone()[0] == 0:
            conn.execute(
                """
                INSERT INTO Users (
                    full_name, email, password_hash, phone, age, gender, blood_group,
                    city, allergies, medical_notes
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    "Demo Patient",
                    "demo@mediguide.local",
                    generate_password_hash("DemoPass123!"),
                    "+91-000-000-0000",
                    28,
                    "Prefer not to say",
                    "O+",
                    "Bengaluru",
                    "None reported (sample)",
                    "Sample educational demo profile.",
                ),
            )

        conn.commit()
    finally:
        conn.close()


def fetch_all(conn: sqlite3.Connection, query: str, params: tuple = ()) -> list[sqlite3.Row]:
    """Execute a SELECT query and return all rows."""
    return conn.execute(query, params).fetchall()


def fetch_one(conn: sqlite3.Connection, query: str, params: tuple = ()) -> Optional[sqlite3.Row]:
    """Execute a SELECT query and return a single row."""
    return conn.execute(query, params).fetchone()
