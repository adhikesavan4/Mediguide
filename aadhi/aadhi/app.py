"""MediGuide AI - Smart Healthcare Assistance System (Educational Prototype)."""

import os
import secrets
from pathlib import Path
from typing import Optional

from flask import (
    Flask,
    flash,
    g,
    jsonify,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from werkzeug.utils import secure_filename

from config import Config
from mediguide.auth import (
    generate_csrf_token,
    get_logged_in_user_id,
    hash_password,
    is_valid_email,
    login_required,
    validate_csrf,
    verify_password,
)
from mediguide.database import fetch_all, fetch_one, get_db_connection, init_db
from mediguide.lab_parser import (
    SAMPLE_LAB_REPORTS,
    deserialize_results,
    extract_text_from_upload,
    get_reference_glossary,
    parse_lab_report_text,
    serialize_results,
)
from mediguide.symptom_ai import analyze_symptoms


def create_app(test_config: Optional[dict] = None) -> Flask:
    """Application factory for MediGuide AI."""
    app = Flask(__name__)
    app.config.from_object(Config)
    if test_config:
        app.config.update(test_config)

    Path(app.config["UPLOAD_FOLDER"]).mkdir(parents=True, exist_ok=True)
    init_db(app.config["DATABASE_PATH"])

    @app.before_request
    def before_request_hooks() -> None:
        g.db = get_db_connection(app.config["DATABASE_PATH"])
        uid = get_logged_in_user_id()
        g.user = fetch_one(g.db, "SELECT * FROM Users WHERE id = ?", (uid,)) if uid else None
        validate_csrf()

    @app.teardown_appcontext
    def close_db(exception: Optional[BaseException] = None) -> None:
        db = g.pop("db", None)
        if db is not None:
            db.close()

    @app.context_processor
    def inject_globals() -> dict:
        return {
            "csrf_token": generate_csrf_token,
            "current_user": getattr(g, "user", None),
            "google_maps_api_key": app.config.get("GOOGLE_MAPS_API_KEY", ""),
        }

    def allowed_file(filename: str) -> bool:
        return "." in filename and filename.rsplit(".", 1)[1].lower() in app.config["ALLOWED_LAB_EXTENSIONS"]

    # ------------------------------------------------------------------
    # 1. Home Page & Global Search
    # ------------------------------------------------------------------
    @app.route("/")
    def index():
        health_topics = fetch_all(
            g.db,
            "SELECT id, condition_name, category, summary, recommended_specialist FROM Health_Information LIMIT 4",
        )
        doctor_count = fetch_one(g.db, "SELECT COUNT(*) AS cnt FROM Doctors")["cnt"]
        symptom_count = fetch_one(g.db, "SELECT COUNT(*) AS cnt FROM Symptoms")["cnt"]
        return render_template(
            "index.html",
            health_topics=health_topics,
            doctor_count=doctor_count,
            symptom_count=symptom_count,
        )

    @app.route("/search")
    def search():
        query = request.args.get("q", "").strip()
        like_q = f"%{query}%"
        conditions = []
        symptoms = []
        doctors = []
        if query:
            conditions = fetch_all(
                g.db,
                """
                SELECT * FROM Health_Information
                WHERE condition_name LIKE ? OR category LIKE ? OR summary LIKE ? OR matched_keywords LIKE ?
                """,
                (like_q, like_q, like_q, like_q),
            )
            symptoms = fetch_all(
                g.db,
                "SELECT * FROM Symptoms WHERE name LIKE ? OR category LIKE ? OR description LIKE ?",
                (like_q, like_q, like_q),
            )
            doctors = fetch_all(
                g.db,
                """
                SELECT * FROM Doctors
                WHERE name LIKE ? OR specialization LIKE ? OR city LIKE ? OR hospital_clinic LIKE ?
                """,
                (like_q, like_q, like_q, like_q),
            )
        return render_template(
            "search.html",
            query=query,
            conditions=conditions,
            symptoms=symptoms,
            doctors=doctors,
        )

    # ------------------------------------------------------------------
    # 2 & 3. Authentication: Login, Register, Logout
    # ------------------------------------------------------------------
    @app.route("/login", methods=["GET", "POST"])
    def login():
        if g.user is not None:
            return redirect(url_for("dashboard"))

        if request.method == "POST":
            email = request.form.get("email", "").strip().lower()
            password = request.form.get("password", "")
            user = fetch_one(g.db, "SELECT * FROM Users WHERE lower(email) = ?", (email,))

            if user and verify_password(user["password_hash"], password):
                session.clear()
                session["user_id"] = user["id"]
                generate_csrf_token()
                flash(f"Welcome back, {user['full_name']}!", "success")
                next_url = request.args.get("next") or request.form.get("next")
                if next_url and next_url.startswith("/"):
                    return redirect(next_url)
                return redirect(url_for("dashboard"))

            flash("Invalid email or password. Please check your credentials and try again.", "danger")

        return render_template("login.html", next_url=request.args.get("next", ""))

    @app.route("/register", methods=["GET", "POST"])
    def register():
        if g.user is not None:
            return redirect(url_for("dashboard"))

        if request.method == "POST":
            full_name = request.form.get("full_name", "").strip()
            email = request.form.get("email", "").strip().lower()
            password = request.form.get("password", "")
            confirm_password = request.form.get("confirm_password", "")
            phone = request.form.get("phone", "").strip()
            city = request.form.get("city", "").strip()
            gender = request.form.get("gender", "").strip()
            age_raw = request.form.get("age", "").strip()

            errors = []
            if len(full_name) < 2:
                errors.append("Full name must be at least 2 characters.")
            if not is_valid_email(email):
                errors.append("Please enter a valid email address.")
            if len(password) < 8:
                errors.append("Password must be at least 8 characters long.")
            if password != confirm_password:
                errors.append("Passwords do not match.")

            age_val = None
            if age_raw:
                try:
                    age_val = int(age_raw)
                    if age_val < 1 or age_val > 120:
                        errors.append("Please enter a valid age between 1 and 120.")
                except ValueError:
                    errors.append("Age must be a valid number.")

            existing = fetch_one(g.db, "SELECT id FROM Users WHERE lower(email) = ?", (email,))
            if existing:
                errors.append("An account with this email already exists.")

            if errors:
                for err in errors:
                    flash(err, "danger")
                return render_template("register.html", form_data=request.form)

            cur = g.db.execute(
                """
                INSERT INTO Users (full_name, email, password_hash, phone, age, gender, city)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (full_name, email, hash_password(password), phone, age_val, gender, city),
            )
            g.db.commit()
            session.clear()
            session["user_id"] = cur.lastrowid
            generate_csrf_token()
            flash("Registration successful! Welcome to MediGuide AI.", "success")
            return redirect(url_for("dashboard"))

        return render_template("register.html", form_data={})

    @app.route("/logout", methods=["GET", "POST"])
    def logout():
        session.clear()
        flash("You have been logged out securely.", "info")
        return redirect(url_for("index"))

    # ------------------------------------------------------------------
    # 4. User Dashboard
    # ------------------------------------------------------------------
    @app.route("/dashboard")
    @login_required
    def dashboard():
        uid = g.user["id"]
        recent_reports = fetch_all(
            g.db,
            "SELECT id, report_title, file_name, has_abnormal, uploaded_at FROM Lab_Reports WHERE user_id = ? ORDER BY id DESC LIMIT 5",
            (uid,),
        )
        recent_consultations = fetch_all(
            g.db,
            """
            SELECT c.*, d.name AS doctor_name, d.specialization
            FROM Consultations c
            JOIN Doctors d ON c.doctor_id = d.id
            WHERE c.user_id = ?
            ORDER BY c.id DESC LIMIT 5
            """,
            (uid,),
        )
        recent_appointments = fetch_all(
            g.db,
            """
            SELECT a.*, d.name AS doctor_name, d.specialization
            FROM Appointments a
            JOIN Doctors d ON a.doctor_id = d.id
            WHERE a.user_id = ?
            ORDER BY a.id DESC LIMIT 5
            """,
            (uid,),
        )
        stats = {
            "reports": fetch_one(g.db, "SELECT COUNT(*) AS cnt FROM Lab_Reports WHERE user_id = ?", (uid,))["cnt"],
            "consultations": fetch_one(g.db, "SELECT COUNT(*) AS cnt FROM Consultations WHERE user_id = ?", (uid,))["cnt"],
            "appointments": fetch_one(g.db, "SELECT COUNT(*) AS cnt FROM Appointments WHERE user_id = ?", (uid,))["cnt"],
        }
        return render_template(
            "dashboard.html",
            stats=stats,
            recent_reports=recent_reports,
            recent_consultations=recent_consultations,
            recent_appointments=recent_appointments,
        )

    # ------------------------------------------------------------------
    # 5. AI Symptom Checker
    # ------------------------------------------------------------------
    @app.route("/symptom-checker", methods=["GET", "POST"])
    def symptom_checker():
        symptoms_rows = fetch_all(g.db, "SELECT * FROM Symptoms ORDER BY category, name")
        grouped_symptoms: dict[str, list] = {}
        for row in symptoms_rows:
            grouped_symptoms.setdefault(row["category"], []).append(row)

        analysis_result = None
        selected_symptoms: list[str] = []
        free_text = ""

        if request.method == "POST":
            selected_symptoms = request.form.getlist("symptoms")
            free_text = request.form.get("free_text", "").strip()

            if not selected_symptoms and not free_text:
                flash("Please select at least one symptom or describe how you feel.", "warning")
            else:
                analysis_result = analyze_symptoms(g.db, selected_symptoms, free_text)

        return render_template(
            "symptom_checker.html",
            grouped_symptoms=grouped_symptoms,
            selected_symptoms=selected_symptoms,
            free_text=free_text,
            analysis=analysis_result,
        )

    # ------------------------------------------------------------------
    # 6. Lab Report Analysis
    # ------------------------------------------------------------------
    @app.route("/lab-report-analysis", methods=["GET", "POST"])
    def lab_report_analysis():
        parsed_report = None
        report_title = ""
        raw_text_input = ""
        saved_report_id = None

        if request.method == "POST":
            report_title = request.form.get("report_title", "").strip() or "Sample Lab Report Review"
            raw_text_input = request.form.get("raw_text", "").strip()
            uploaded_file = request.files.get("lab_file")
            file_name = "pasted_report.txt"

            if uploaded_file and uploaded_file.filename:
                safe_name = secure_filename(uploaded_file.filename)
                if not allowed_file(safe_name):
                    flash("Unsupported file format. Please upload .txt, .csv, .json, or .pdf.", "danger")
                    return redirect(url_for("lab_report_analysis"))
                file_bytes = uploaded_file.read()
                try:
                    raw_text_input = extract_text_from_upload(safe_name, file_bytes)
                    file_name = safe_name
                except Exception as exc:
                    flash(f"Could not extract text from file: {exc}", "danger")
                    return redirect(url_for("lab_report_analysis"))

            if not raw_text_input:
                flash("Please upload a sample lab report file, paste report text, or load a sample report.", "warning")
            else:
                parsed_report = parse_lab_report_text(raw_text_input)
                if g.user is not None:
                    cur = g.db.execute(
                        """
                        INSERT INTO Lab_Reports (
                            user_id, file_name, report_title, raw_text,
                            extracted_results_json, summary_notes, has_abnormal
                        ) VALUES (?, ?, ?, ?, ?, ?, ?)
                        """,
                        (
                            g.user["id"],
                            file_name,
                            report_title,
                            raw_text_input,
                            serialize_results(parsed_report["results"]),
                            parsed_report["summary_notes"],
                            1 if parsed_report["has_abnormal"] else 0,
                        ),
                    )
                    g.db.commit()
                    saved_report_id = cur.lastrowid
                    flash("Lab report analyzed and saved to your educational history.", "success")
                else:
                    flash("Report analyzed! Log in to save reports to your dashboard history.", "info")

        # Load a specific saved report if requested via ?view=<id>
        view_id = request.args.get("view", type=int)
        if view_id and g.user is not None and parsed_report is None:
            saved = fetch_one(
                g.db,
                "SELECT * FROM Lab_Reports WHERE id = ? AND user_id = ?",
                (view_id, g.user["id"]),
            )
            if saved:
                results = deserialize_results(saved["extracted_results_json"])
                abnormal_count = sum(1 for r in results if r.get("status") in ("Low", "High"))
                parsed_report = {
                    "results": results,
                    "abnormal_count": abnormal_count,
                    "normal_count": len(results) - abnormal_count,
                    "has_abnormal": bool(saved["has_abnormal"]),
                    "summary_notes": saved["summary_notes"],
                    "disclaimer": "Educational Prototype Only: Reference ranges vary by lab, age, and sex.",
                }
                report_title = saved["report_title"]
                raw_text_input = saved["raw_text"]
                saved_report_id = saved["id"]

        saved_reports = []
        if g.user is not None:
            saved_reports = fetch_all(
                g.db,
                "SELECT id, file_name, report_title, summary_notes, has_abnormal, uploaded_at FROM Lab_Reports WHERE user_id = ? ORDER BY id DESC",
                (g.user["id"],),
            )

        return render_template(
            "lab_report.html",
            parsed_report=parsed_report,
            report_title=report_title,
            raw_text_input=raw_text_input,
            saved_report_id=saved_report_id,
            saved_reports=saved_reports,
            sample_reports=SAMPLE_LAB_REPORTS,
            glossary=get_reference_glossary(),
        )

    @app.route("/lab-report-analysis/<int:report_id>/delete", methods=["POST"])
    @login_required
    def delete_lab_report(report_id: int):
        g.db.execute("DELETE FROM Lab_Reports WHERE id = ? AND user_id = ?", (report_id, g.user["id"]))
        g.db.commit()
        flash("Saved lab report removed.", "info")
        return redirect(url_for("lab_report_analysis"))

    @app.route("/api/sample-lab-report/<sample_key>")
    def api_sample_lab_report(sample_key: str):
        sample = SAMPLE_LAB_REPORTS.get(sample_key)
        if not sample:
            return jsonify({"error": "Sample report not found"}), 404
        return jsonify(sample)

    # ------------------------------------------------------------------
    # 7. Doctor Finder (with Google Maps integration / fallback)
    # ------------------------------------------------------------------
    @app.route("/doctor-finder")
    def doctor_finder():
        location = request.args.get("location", "").strip()
        specialization = request.args.get("specialization", "").strip()
        mode = request.args.get("mode", "").strip()

        query = "SELECT * FROM Doctors WHERE 1=1"
        params: list[str] = []

        if location:
            query += " AND (lower(city) LIKE ? OR lower(address) LIKE ? OR lower(hospital_clinic) LIKE ?)"
            loc_like = f"%{location.lower()}%"
            params.extend([loc_like, loc_like, loc_like])

        if specialization:
            query += " AND lower(specialization) = ?"
            params.append(specialization.lower())

        if mode:
            query += " AND lower(consultation_modes) LIKE ?"
            params.append(f"%{mode.lower()}%")

        query += " ORDER BY city, name"
        doctors = fetch_all(g.db, query, tuple(params))

        specializations = [
            row["specialization"]
            for row in fetch_all(g.db, "SELECT DISTINCT specialization FROM Doctors ORDER BY specialization")
        ]
        cities = [
            row["city"]
            for row in fetch_all(g.db, "SELECT DISTINCT city FROM Doctors ORDER BY city")
        ]

        doctors_map_data = [
            {
                "id": d["id"],
                "name": d["name"],
                "specialization": d["specialization"],
                "hospital_clinic": d["hospital_clinic"],
                "address": d["address"],
                "city": d["city"],
                "lat": d["latitude"],
                "lng": d["longitude"],
                "modes": d["consultation_modes"],
            }
            for d in doctors
        ]

        return render_template(
            "doctor_finder.html",
            doctors=doctors,
            doctors_map_data=doctors_map_data,
            specializations=specializations,
            cities=cities,
            filters={"location": location, "specialization": specialization, "mode": mode},
        )

    # ------------------------------------------------------------------
    # 8. Online Consultation
    # ------------------------------------------------------------------
    @app.route("/online-consultation", methods=["GET", "POST"])
    @login_required
    def online_consultation():
        online_doctors = fetch_all(
            g.db,
            "SELECT * FROM Doctors WHERE lower(consultation_modes) LIKE '%online%' ORDER BY name",
        )
        preselected_doctor_id = request.args.get("doctor_id", type=int)

        if request.method == "POST":
            doctor_id = request.form.get("doctor_id", type=int)
            preferred_date = request.form.get("preferred_date", "").strip()
            preferred_slot = request.form.get("preferred_slot", "").strip()
            symptoms_summary = request.form.get("symptoms_summary", "").strip()
            notes = request.form.get("notes", "").strip()

            doctor = fetch_one(g.db, "SELECT * FROM Doctors WHERE id = ?", (doctor_id,)) if doctor_id else None
            if not doctor:
                flash("Please select a valid doctor from the sample directory.", "danger")
            elif not preferred_date or not preferred_slot or not symptoms_summary:
                flash("Please fill in the preferred date, time slot, and brief reason/symptoms.", "warning")
            else:
                room_code = f"MG-DEMO-{secrets.token_hex(3).upper()}"
                g.db.execute(
                    """
                    INSERT INTO Consultations (
                        user_id, doctor_id, preferred_date, preferred_slot,
                        symptoms_summary, consultation_type, status, meeting_room_code, notes
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        g.user["id"],
                        doctor["id"],
                        preferred_date,
                        preferred_slot,
                        symptoms_summary,
                        "Online Video (Placeholder)",
                        "Requested (Demo)",
                        room_code,
                        notes,
                    ),
                )
                g.db.commit()
                flash(f"Online consultation request submitted (Demo Room: {room_code}).", "success")
                return redirect(url_for("online_consultation"))

        consultations = fetch_all(
            g.db,
            """
            SELECT c.*, d.name AS doctor_name, d.specialization, d.hospital_clinic
            FROM Consultations c
            JOIN Doctors d ON c.doctor_id = d.id
            WHERE c.user_id = ?
            ORDER BY c.id DESC
            """,
            (g.user["id"],),
        )

        return render_template(
            "online_consultation.html",
            doctors=online_doctors,
            consultations=consultations,
            preselected_doctor_id=preselected_doctor_id,
        )

    @app.route("/online-consultation/<int:consult_id>/action", methods=["POST"])
    @login_required
    def consultation_action(consult_id: int):
        action = request.form.get("action", "")
        if action == "cancel":
            new_status = "Cancelled"
            msg = "Online consultation request cancelled."
        elif action == "confirm_demo":
            new_status = "Scheduled (Demo)"
            msg = "Demo consultation marked as Scheduled for video placeholder preview."
        else:
            flash("Invalid action.", "danger")
            return redirect(url_for("online_consultation"))

        g.db.execute(
            "UPDATE Consultations SET status = ? WHERE id = ? AND user_id = ?",
            (new_status, consult_id, g.user["id"]),
        )
        g.db.commit()
        flash(msg, "info")
        return redirect(url_for("online_consultation"))

    # ------------------------------------------------------------------
    # 9. Offline Appointment
    # ------------------------------------------------------------------
    @app.route("/offline-appointment", methods=["GET", "POST"])
    @login_required
    def offline_appointment():
        city_filter = request.args.get("city", "").strip()
        doc_query = "SELECT * FROM Doctors WHERE lower(consultation_modes) LIKE '%offline%'"
        params: list[str] = []
        if city_filter:
            doc_query += " AND lower(city) LIKE ?"
            params.append(f"%{city_filter.lower()}%")
        doc_query += " ORDER BY city, name"
        offline_doctors = fetch_all(g.db, doc_query, tuple(params))

        all_cities = [
            r["city"]
            for r in fetch_all(
                g.db,
                "SELECT DISTINCT city FROM Doctors WHERE lower(consultation_modes) LIKE '%offline%' ORDER BY city",
            )
        ]
        preselected_doctor_id = request.args.get("doctor_id", type=int)

        if request.method == "POST":
            doctor_id = request.form.get("doctor_id", type=int)
            preferred_date = request.form.get("preferred_date", "").strip()
            preferred_time = request.form.get("preferred_time", "").strip()
            reason = request.form.get("reason", "").strip()

            doctor = fetch_one(g.db, "SELECT * FROM Doctors WHERE id = ?", (doctor_id,)) if doctor_id else None
            if not doctor:
                flash("Please choose a valid clinic/doctor from the sample list.", "danger")
            elif not preferred_date or not preferred_time or not reason:
                flash("Please provide preferred date, time, and reason for visit.", "warning")
            else:
                g.db.execute(
                    """
                    INSERT INTO Appointments (
                        user_id, doctor_id, clinic_name, clinic_address,
                        preferred_date, preferred_time, reason, status
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        g.user["id"],
                        doctor["id"],
                        doctor["hospital_clinic"],
                        f"{doctor['address']}, {doctor['city']}",
                        preferred_date,
                        preferred_time,
                        reason,
                        "Booked (Demo)",
                    ),
                )
                g.db.commit()
                flash("Offline clinic appointment request recorded (Educational Demo).", "success")
                return redirect(url_for("offline_appointment"))

        appointments = fetch_all(
            g.db,
            """
            SELECT a.*, d.name AS doctor_name, d.specialization, d.phone AS clinic_phone, d.latitude, d.longitude
            FROM Appointments a
            JOIN Doctors d ON a.doctor_id = d.id
            WHERE a.user_id = ?
            ORDER BY a.id DESC
            """,
            (g.user["id"],),
        )

        return render_template(
            "offline_appointment.html",
            doctors=offline_doctors,
            cities=all_cities,
            city_filter=city_filter,
            appointments=appointments,
            preselected_doctor_id=preselected_doctor_id,
        )

    @app.route("/offline-appointment/<int:appt_id>/cancel", methods=["POST"])
    @login_required
    def cancel_appointment(appt_id: int):
        g.db.execute(
            "UPDATE Appointments SET status = 'Cancelled' WHERE id = ? AND user_id = ?",
            (appt_id, g.user["id"]),
        )
        g.db.commit()
        flash("Offline appointment cancelled.", "info")
        return redirect(url_for("offline_appointment"))

    # ------------------------------------------------------------------
    # 10. User Profile
    # ------------------------------------------------------------------
    @app.route("/profile", methods=["GET", "POST"])
    @login_required
    def profile():
        if request.method == "POST":
            form_type = request.form.get("form_type", "profile")

            if form_type == "password":
                current_pw = request.form.get("current_password", "")
                new_pw = request.form.get("new_password", "")
                confirm_pw = request.form.get("confirm_new_password", "")

                if not verify_password(g.user["password_hash"], current_pw):
                    flash("Current password is incorrect.", "danger")
                elif len(new_pw) < 8:
                    flash("New password must be at least 8 characters long.", "danger")
                elif new_pw != confirm_pw:
                    flash("New passwords do not match.", "danger")
                else:
                    g.db.execute(
                        "UPDATE Users SET password_hash = ? WHERE id = ?",
                        (hash_password(new_pw), g.user["id"]),
                    )
                    g.db.commit()
                    flash("Password updated securely.", "success")
                return redirect(url_for("profile"))

            full_name = request.form.get("full_name", "").strip()
            phone = request.form.get("phone", "").strip()
            age_raw = request.form.get("age", "").strip()
            gender = request.form.get("gender", "").strip()
            blood_group = request.form.get("blood_group", "").strip()
            city = request.form.get("city", "").strip()
            allergies = request.form.get("allergies", "").strip()
            medical_notes = request.form.get("medical_notes", "").strip()

            if len(full_name) < 2:
                flash("Full name must be at least 2 characters.", "danger")
                return redirect(url_for("profile"))

            age_val = None
            if age_raw:
                try:
                    age_val = int(age_raw)
                    if age_val < 1 or age_val > 120:
                        flash("Age must be between 1 and 120.", "danger")
                        return redirect(url_for("profile"))
                except ValueError:
                    flash("Age must be a valid integer.", "danger")
                    return redirect(url_for("profile"))

            g.db.execute(
                """
                UPDATE Users
                SET full_name = ?, phone = ?, age = ?, gender = ?,
                    blood_group = ?, city = ?, allergies = ?, medical_notes = ?
                WHERE id = ?
                """,
                (full_name, phone, age_val, gender, blood_group, city, allergies, medical_notes, g.user["id"]),
            )
            g.db.commit()
            flash("Profile details updated successfully.", "success")
            return redirect(url_for("profile"))

        return render_template("profile.html")

    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=os.environ.get("FLASK_DEBUG", "1") == "1", host="127.0.0.1", port=5000)
