"""Comprehensive integration and unit tests for MediGuide AI."""

import io
import re
import sqlite3
import pytest

from app import create_app
from mediguide.lab_parser import parse_lab_report_text


@pytest.fixture()
def client(tmp_path):
    db_file = tmp_path / "test_mediguide.db"
    upload_dir = tmp_path / "uploads"
    app = create_app(
        {
            "TESTING": True,
            "DATABASE_PATH": str(db_file),
            "UPLOAD_FOLDER": str(upload_dir),
            "SECRET_KEY": "test-secret-key",
        }
    )
    with app.test_client() as test_client:
        yield test_client, str(db_file)


def _extract_csrf(html_bytes: bytes) -> str:
    html = html_bytes.decode("utf-8")
    match = re.search(r'name="csrf_token"\s+value="([^"]+)"', html)
    assert match, "CSRF token not found in form HTML"
    return match.group(1)


def _login_demo(test_client) -> None:
    resp = test_client.get("/login")
    token = _extract_csrf(resp.data)
    login_resp = test_client.post(
        "/login",
        data={
            "csrf_token": token,
            "email": "demo@mediguide.local",
            "password": "DemoPass123!",
        },
        follow_redirects=True,
    )
    assert login_resp.status_code == 200
    assert b"Hello, Demo Patient" in login_resp.data


def test_database_has_all_seven_tables(client):
    _, db_path = client
    conn = sqlite3.connect(db_path)
    tables = {
        row[0]
        for row in conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
    }
    conn.close()
    expected = {
        "Users",
        "Symptoms",
        "Health_Information",
        "Lab_Reports",
        "Doctors",
        "Appointments",
        "Consultations",
    }
    assert expected.issubset(tables)


def test_public_pages_and_search(client):
    test_client, _ = client
    for path in ["/", "/login", "/register", "/symptom-checker", "/lab-report-analysis", "/doctor-finder"]:
        res = test_client.get(path)
        assert res.status_code == 200

    search_res = test_client.get("/search?q=fever")
    assert search_res.status_code == 200
    assert b"Fever" in search_res.data


def test_registration_login_and_profile_update(client):
    test_client, _ = client
    reg_get = test_client.get("/register")
    token = _extract_csrf(reg_get.data)

    reg_post = test_client.post(
        "/register",
        data={
            "csrf_token": token,
            "full_name": "Test User",
            "email": "testuser@example.com",
            "password": "StrongPassword123",
            "confirm_password": "StrongPassword123",
            "city": "Bengaluru",
            "age": "30",
            "gender": "Female",
        },
        follow_redirects=True,
    )
    assert reg_post.status_code == 200
    assert b"Hello, Test User" in reg_post.data

    # Update profile
    prof_get = test_client.get("/profile")
    assert prof_get.status_code == 200
    prof_token = _extract_csrf(prof_get.data)
    prof_post = test_client.post(
        "/profile",
        data={
            "csrf_token": prof_token,
            "form_type": "profile",
            "full_name": "Test User Updated",
            "phone": "9999999999",
            "city": "Mumbai",
            "age": "31",
            "gender": "Female",
            "blood_group": "A+",
            "allergies": "Dust",
            "medical_notes": "Educational note",
        },
        follow_redirects=True,
    )
    assert prof_post.status_code == 200
    assert b"Test User Updated" in prof_post.data


def test_symptom_checker_matching_and_emergency_warning(client):
    test_client, _ = client
    get_res = test_client.get("/symptom-checker")
    token = _extract_csrf(get_res.data)

    post_res = test_client.post(
        "/symptom-checker",
        data={
            "csrf_token": token,
            "symptoms": ["Fever", "Cough", "Sore Throat"],
            "free_text": "I also have body aches and chills",
        },
    )
    assert post_res.status_code == 200
    assert b"Not a Medical Diagnosis" in post_res.data
    assert b"Seasonal Influenza-Like Illness" in post_res.data

    # Emergency flag check
    emerg_res = test_client.post(
        "/symptom-checker",
        data={
            "csrf_token": token,
            "symptoms": ["Chest Pain or Pressure"],
            "free_text": "feeling breathless",
        },
    )
    assert emerg_res.status_code == 200
    assert b"Urgent Medical Attention Recommended" in emerg_res.data


def test_lab_report_parser_and_upload_flow(client):
    parsed = parse_lab_report_text(
        "Hemoglobin: 10.5 g/dL\nFasting Blood Glucose: 92 mg/dL\nTotal Cholesterol: 240 mg/dL"
    )
    assert parsed["has_abnormal"] is True
    statuses = {r["test_name"]: r["status"] for r in parsed["results"]}
    assert statuses["Hemoglobin"] == "Low"
    assert statuses["Fasting Blood Glucose"] == "Normal"
    assert statuses["Total Cholesterol"] == "High"

    test_client, _ = client
    _login_demo(test_client)

    get_lab = test_client.get("/lab-report-analysis")
    token = _extract_csrf(get_lab.data)

    csv_content = b"Test Name,Value,Unit\nTSH,5.9,mIU/L\nVitamin D,35,ng/mL\n"
    upload_res = test_client.post(
        "/lab-report-analysis",
        data={
            "csrf_token": token,
            "report_title": "Uploaded CSV Sample",
            "lab_file": (io.BytesIO(csv_content), "sample.csv"),
        },
        content_type="multipart/form-data",
        follow_redirects=True,
    )
    assert upload_res.status_code == 200
    assert b"Uploaded CSV Sample" in upload_res.data
    assert b"High" in upload_res.data
    assert b"Normal" in upload_res.data


def test_doctor_finder_and_consultation_bookings(client):
    test_client, _ = client

    # Doctor Finder filtering
    finder_res = test_client.get("/doctor-finder?location=Bengaluru&specialization=Cardiologist")
    assert finder_res.status_code == 200
    assert b"Dr. M. Nair" in finder_res.data
    assert b"Sample Directory Notice" in finder_res.data

    _login_demo(test_client)

    # Online Consultation booking
    oc_get = test_client.get("/online-consultation")
    assert oc_get.status_code == 200
    oc_token = _extract_csrf(oc_get.data)
    oc_post = test_client.post(
        "/online-consultation",
        data={
            "csrf_token": oc_token,
            "doctor_id": "1",
            "preferred_date": "2026-12-01",
            "preferred_slot": "10:00 AM - 10:30 AM",
            "symptoms_summary": "Mild seasonal cough",
            "notes": "Demo request",
        },
        follow_redirects=True,
    )
    assert oc_post.status_code == 200
    assert b"MG-DEMO-" in oc_post.data

    # Offline Appointment booking
    oa_get = test_client.get("/offline-appointment")
    assert oa_get.status_code == 200
    oa_token = _extract_csrf(oa_get.data)
    oa_post = test_client.post(
        "/offline-appointment",
        data={
            "csrf_token": oa_token,
            "doctor_id": "1",
            "preferred_date": "2026-12-05",
            "preferred_time": "11:00 AM",
            "reason": "General checkup",
        },
        follow_redirects=True,
    )
    assert oa_post.status_code == 200
    assert b"Booked (Demo)" in oa_post.data

    # Dashboard shows both
    dash = test_client.get("/dashboard")
    assert dash.status_code == 200
    assert b"Sample Community Health Clinic" in dash.data
