"""
Therapy Practice Manager - Clinical metrics dashboard.
"""
from datetime import datetime, timedelta

from flask import (
    Flask,
    render_template,
    request,
    redirect,
    session,
    Response,
    flash,
    jsonify
)

import mysql.connector


app = Flask(__name__)
app.secret_key = "secretkey"

# MYSQL CONNECTION

db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="YOUR_PASSWORD",
    database="minipractice"
)

# TABLES CREATION

init_cursor = db.cursor()

init_cursor.execute("""
CREATE TABLE IF NOT EXISTS patients(
id INT AUTO_INCREMENT PRIMARY KEY,
name VARCHAR(100),
email VARCHAR(100) UNIQUE,
phone VARCHAR(20),
birth_date DATE,
notes TEXT
)
""")

init_cursor.execute("""
CREATE TABLE IF NOT EXISTS sessions(
id INT AUTO_INCREMENT PRIMARY KEY,
patient_id INT,
date_session DATE,
horary TIME,
cost DECIMAL(10,2),
state VARCHAR(20),
FOREIGN KEY (patient_id)
REFERENCES patients(id)
ON DELETE CASCADE
)
""")

init_cursor.execute("""
CREATE TABLE IF NOT EXISTS users(
id INT AUTO_INCREMENT PRIMARY KEY,
email VARCHAR(100),
password VARCHAR(100)
)
""")

db.commit()


# LOGIN

@app.route("/login", methods=["GET", "POST"])
def login():
    """User login"""

    if request.method == "POST":

        email = request.form["email"]
        password = request.form["password"]

        cursor = db.cursor()

        cursor.execute(
            "SELECT * FROM users WHERE email=%s AND password=%s",
            (email, password)
        )

        user = cursor.fetchone()

        if user:
            session["user"] = user[1]
            return redirect("/")
        flash("Invalid credentials")

    return render_template("login.html")

# LOGOUT


@app.route("/logout")
def logout():
    """Logout on the website"""

    session.pop("user", None)
    return redirect("/login")


# DASHBOARD

@app.route("/")
def dashboard():
    """Cinical Dashboard"""

    if "user" not in session:
        return redirect("/login")

    month = request.args.get("month")

    if month:
        year, month_num = month.split("-")
    else:
        today = datetime.today()
        year = today.year
        month_num = today.month
        month = f"{year}-{month_num:02d}"

    cursor = db.cursor()

    # TOTAL PATIENTS
    cursor.execute("SELECT COUNT(*) FROM patients")
    total_patients = cursor.fetchone()[0]

    # SESSIONS PER MONTH
    cursor.execute("""
    SELECT COUNT(*)
    FROM sessions
    WHERE YEAR(date_session)=%s
    AND MONTH(date_session)=%s
    """, (year, month_num))
    sessions_month = cursor.fetchone()[0]

    # COMPLETED SESSIONS PER MONTH
    cursor.execute("""
    SELECT COUNT(*)
    FROM sessions
    WHERE state='completed'
    AND YEAR(date_session)=%s
    AND MONTH(date_session)=%s
    """, (year, month_num))
    sessions_completed = cursor.fetchone()[0]

    # CANCELED SESSIONS PER MONTH
    cursor.execute("""
    SELECT COUNT(*)
    FROM sessions
    WHERE state='canceled'
    AND YEAR(date_session)=%s
    AND MONTH(date_session)=%s
    """, (year, month_num))

    sessions_canceled = cursor.fetchone()[0]

    # EARNINGS PER MONTH
    cursor.execute("""
    SELECT IFNULL(SUM(cost),0)
    FROM sessions
    WHERE state='completed'
    AND YEAR(date_session)=%s
    AND MONTH(date_session)=%s
    """, (year, month_num))
    earnings = cursor.fetchone()[0] or 0

    # CANCEL RATE PER MONTH
    if sessions_month > 0:
        cancel_rate = round((sessions_canceled / sessions_month) * 100, 1)
    else:
        cancel_rate = 0

    return render_template(
        "dashboard.html",
        total_patients=total_patients,
        sessions_month=sessions_month,
        sessions_completed=sessions_completed,
        sessions_canceled=sessions_canceled,
        earnings=earnings,
        cancel_rate=cancel_rate,
        month_selected=month
    )


# PATIENTS

@app.route("/patients")
def patients():
    """Patients list"""

    cursor = db.cursor()
    cursor.execute("SELECT * FROM patients")

    patients_list = cursor.fetchall()

    return render_template(
        "patients/patients.html",
        patients=patients_list
    )

# ADD PATIENT


@app.route("/patients/add", methods=["GET", "POST"])
def add_patient():
    """Add patient to the Patients list"""

    if request.method == "POST":

        name = request.form["name"]
        email = request.form["email"]
        phone = request.form["phone"]
        birth_date = request.form["birth_date"]
        notes = request.form["notes"]

        cursor = db.cursor()

        # VALIDATING DUPLICATES

        cursor.execute(
            """
            SELECT id FROM patients
            WHERE email=%s
            OR phone=%s
            OR (name=%s AND birth_date=%s)
            """,
            (email, phone, name, birth_date)
        )

        exist = cursor.fetchone()

        if exist:
            flash("This patient could be duplicated")
            return redirect("/patients/add")

        cursor.execute(
            """
            INSERT INTO patients
            (name,email,phone,birth_date,notes)
            VALUES(%s,%s,%s,%s,%s)
            """,
            (name, email, phone, birth_date, notes)
        )

        db.commit()

        return redirect("/patients")

    return render_template("patients/add.html")


# PATIENTS PROFILE

@app.route("/patients/<int:id>")
def profile_patient(id):
    """Shows the profile of the patient selected"""

    cursor = db.cursor()

    cursor.execute(
        "SELECT * FROM patients WHERE id=%s",
        (id,)
    )

    patient = cursor.fetchone()

    cursor.execute("""
    SELECT date_session,horary,cost,state
    FROM sessions
    WHERE patient_id=%s
    ORDER BY date_session DESC, horary DESC
    """, (id,))

    sessions = cursor.fetchall()

    return render_template(
        "patients/profile.html",
        patient=patient,
        sessions=sessions
    )


# EDIT PATIENTS

@app.route("/patients/edit/<int:id>", methods=["GET", "POST"])
def edit_patient(id):
    """Edit a patient of the list patients"""

    cursor = db.cursor()

    if request.method == "POST":

        name = request.form["name"]
        email = request.form["email"]
        phone = request.form["phone"]
        birth_date = request.form["birth_date"]
        notes = request.form["notes"]

        cursor.execute(
            """
            UPDATE patients
            SET name=%s,email=%s,phone=%s,
            birth_date=%s,notes=%s
            WHERE id=%s
            """,
            (name, email, phone, birth_date, notes, id)
        )

        db.commit()

        return redirect("/patients")

    cursor.execute("SELECT * FROM patients WHERE id=%s", (id,))
    patient = cursor.fetchone()

    return render_template(
        "patients/edit.html",
        patient=patient
    )

# DELETE PATIENTS


@app.route("/patients/delete/<int:id>")
def delete_patient(id):
    """Delete a patient from the list of patients"""

    cursor = db.cursor()

    cursor.execute(
        "DELETE FROM patients WHERE id=%s",
        (id,)
    )

    db.commit()

    return redirect("/patients")


# SESSIONS

@app.route("/sessions")
def view_sessions():
    """List of sessions"""

    cursor = db.cursor()

    cursor.execute("""
    SELECT patients.name, date_session, horary, cost, state
    FROM sessions
    JOIN patients
    ON sessions.patient_id = patients.id
    ORDER BY date_session DESC, horary DESC
    """)

    sessions = cursor.fetchall()

    return render_template(
        "sessions/sessions.html",
        sessions=sessions
    )


# REGISTER SESSIONS

@app.route("/sessions/register", methods=["GET", "POST"])
def register_session():
    """Register a session"""

    cursor = db.cursor()
    cursor.execute("SELECT * FROM patients ORDER BY name")
    list_patients = cursor.fetchall()

    if request.method == "POST":
        patient_id = request.form["patient_id"]
        date_session = request.form["date_session"]
        horary = request.form["horary"]
        cost = request.form["cost"]
        state = request.form["state"]

        # Convert horary to datetime
        start = datetime.strptime(horary, "%H:%M")
        end = start + timedelta(minutes=50)

        # Check for overlapping sessions
        cursor.execute("""
        SELECT horary FROM sessions
        WHERE date_session=%s AND state != 'canceled'
        """, (date_session,))
        sessions = cursor.fetchall()

        for s in sessions:
            hor = s[0]
            # Handle timedelta returned by MySQL
            if isinstance(hor, timedelta):
                total_seconds = int(hor.total_seconds())
                h = total_seconds // 3600
                m = (total_seconds % 3600) // 60
                existed_start = datetime.strptime(f"{h:02d}:{m:02d}", "%H:%M")
            else:
                existed_start = datetime.strptime(
                    hor.strftime("%H:%M"), "%H:%M")
            existed_end = existed_start + timedelta(minutes=50)

            if start < existed_end and end > existed_start:
                flash("This time is busy for another session")
                return redirect("/sessions/register")

        cursor.execute("""
        INSERT INTO sessions(patient_id,date_session,horary,cost,state)
        VALUES(%s,%s,%s,%s,%s)
        """, (patient_id, date_session, horary, cost, state))
        db.commit()

        return redirect("/sessions")

    return render_template(
        "sessions/register.html",
        patients=list_patients
    )


# CANCEL SESSIONS QUICKLY

@app.route("/sessions/cancel/<int:id>")
def cancel_session(id):
    """Cancel a session from the calendar"""

    cursor = db.cursor()

    cursor.execute(
        "UPDATE sessions SET state='canceled' WHERE id=%s",
        (id,)
    )

    db.commit()

    return redirect("/calendar")


# COMPLET SESSIONS QUICKLY

@app.route("/sessions/complete/<int:id>")
def complet_session(id):
    """Complete a session from the calendar"""

    cursor = db.cursor()

    cursor.execute(
        """
        UPDATE sessions
        SET state='completed'
        WHERE id=%s
        """,
        (id,)
    )

    db.commit()

    return redirect("/calendar")


# RESCHEDULE SESSIONS

@app.route("/sessions/reschedule", methods=["POST"])
def reschedule_sesion():
    """Reschedule a session safely from the calendar"""

    data = request.get_json()
    session_id = data["id"]
    datetime_str = str(data["date_session"])

    date_session = datetime_str.split("T")[0]
    horary = datetime_str.split("T")[1][:5]

    start = datetime.strptime(horary, "%H:%M")
    end = start + timedelta(minutes=50)

    cursor = db.cursor()
    cursor.execute("""
    SELECT horary FROM sessions
    WHERE date_session=%s AND id != %s AND state != 'canceled'
    """, (date_session, session_id))
    sessions = cursor.fetchall()

    for s in sessions:
        hor = s[0]
        if isinstance(hor, timedelta):
            total_seconds = int(hor.total_seconds())
            h = total_seconds // 3600
            m = (total_seconds % 3600) // 60
            existed_start = datetime.strptime(f"{h:02d}:{m:02d}", "%H:%M")
        else:
            existed_start = datetime.strptime(hor.strftime("%H:%M"), "%H:%M")
        existed_end = existed_start + timedelta(minutes=50)

        if start < existed_end and end > existed_start:
            return jsonify({
                "status": "error",
                "message": "This time is busy for another session"
            })

    cursor.execute("""
    UPDATE sessions
    SET date_session=%s, horary=%s
    WHERE id=%s
    """, (date_session, horary, session_id))
    db.commit()

    return jsonify({"status": "ok"})


# CALENDAR

@app.route("/calendar")
def calendar():
    """Calendar view"""

    cursor = db.cursor()

    cursor.execute("SELECT * FROM patients ORDER BY name")
    list_patients = cursor.fetchall()

    return render_template(
        "calendar.html",
        patients=list_patients
    )


# API/SESSIONS

@app.route("/api/sessions")
def api_sessions():
    """Calls the events"""

    cursor = db.cursor()

    cursor.execute("""
    SELECT patients.name, date_session, horary, state, cost, sessions.id
    FROM sessions
    JOIN patients
    ON sessions.patient_id = patients.id
    """)

    sessions = cursor.fetchall()

    events = []

    for s in sessions:

        name = s[0]
        date_session = s[1]
        horary_db = s[2]
        state = s[3]
        cost = s[4]
        session_id = s[5]

        # Convert to the correct horary
        if isinstance(horary_db, timedelta):

            total_sec = int(horary_db.total_seconds())
            hours = total_sec // 3600
            minutes = (total_sec % 3600) // 60

            horary = datetime.strptime(f"{hours}:{minutes}", "%H:%M").time()

        else:
            horary = horary_db

        start = datetime.combine(date_session, horary)
        end = start + timedelta(minutes=50)

        color = "#3788d8"

        if state == "completed":
            color = "#28a745"

        elif state == "canceled":
            color = "#dc3545"

        events.append({
            "id": session_id,
            "title": name,
            "start": start.strftime("%Y-%m-%dT%H:%M:%S"),
            "end": end.strftime("%Y-%m-%dT%H:%M:%S"),
            "color": color,
            "extendedProps": {
                "state": state,
                "cost": float(cost)
            }
        })

    return jsonify(events)


# CREATE SESSION QUICKLY
@app.route("/calendar/create-session", methods=["POST"])
def create_session_calendar():
    """Create a session from the calendar"""

    data = request.get_json()
    patient_id = data["patient_id"]
    date_session = data["date_session"].split("T")[0]
    horary = data["horary"]
    cost = data["cost"]

    start = datetime.strptime(horary, "%H:%M")
    end = start + timedelta(minutes=50)

    cursor = db.cursor()
    cursor.execute("""
    SELECT horary FROM sessions
    WHERE date_session=%s AND state != 'canceled'
    """, (date_session,))
    sessions = cursor.fetchall()

    for s in sessions:
        hor = s[0]
        if isinstance(hor, timedelta):
            total_seconds = int(hor.total_seconds())
            h = total_seconds // 3600
            m = (total_seconds % 3600) // 60
            existed_start = datetime.strptime(f"{h:02d}:{m:02d}", "%H:%M")
        else:
            existed_start = datetime.strptime(hor.strftime("%H:%M"), "%H:%M")
        existed_end = existed_start + timedelta(minutes=50)

        if start < existed_end and end > existed_start:
            return jsonify({
                "status": "error",
                "message": "There is another session scheduled at this time"
            })

    cursor.execute("""
    INSERT INTO sessions(patient_id,date_session,horary,cost,state)
    VALUES(%s,%s,%s,%s,'scheduled')
    """, (patient_id, date_session, horary, cost))
    db.commit()

    return jsonify({"status": "ok"})


# EXPORT CSV

@app.route("/sessions/export")
def export_sesiones():
    """Export CSV"""

    cursor = db.cursor()

    cursor.execute("""
    SELECT patients.name, date_session, horary, cost, state
    FROM sessions
    JOIN patients
    ON sessions.patient_id = patients.id
    ORDER BY date_session DESC, horary DESC
    """)

    sessions = cursor.fetchall()

    output = "Patient,date_session,Horary,Cost,State\n"

    for s in sessions:
        output += f"{s[0]},{s[1]},{s[2]},{s[3]},{s[4]}\n"

    return Response(
        output,
        mimetype="text/csv",
        headers={
            "Content-disposition":
            "attachment; filename=sesiones.csv"
        }
    )


if __name__ == "__main__":
    app.run(debug=True)
