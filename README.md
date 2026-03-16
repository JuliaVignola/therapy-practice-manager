# Therapy Practice Manager

A web application to manage therapy sessions and patients, track clinical metrics, and schedule appointments efficiently. Built to help therapists organize their practice, prevent overlapping sessions, and monitor performance metrics.

## Technologies

- **Python 3.11** – Backend logic
- **Flask** – Web framework
- **MySQL** – Database management
- **Bootstrap 5** – Frontend styling and responsive design
- **FullCalendar 6** – Interactive session calendar with drag-and-drop
- **HTML / CSS / JavaScript** – Frontend structure and interactivity

## Features

- Add, edit, and delete patients
- Register, complete, cancel, and reschedule therapy sessions
- Interactive calendar with drag-and-drop scheduling
- Prevent overlapping sessions automatically
- Export sessions to CSV
- Dashboard with metrics: total patients, completed sessions, canceled sessions, monthly earnings, cancel rate

## Installation

1. **Clone the repository**:

```bash
git clone https://github.com/yourusername/therapy-practice-manager.git
cd therapy-practice-manager
```

2. **Create and activate a virtual environment**:

```bash
python -m venv venv
# Windows
venv\Scripts\activate
# Linux / macOS
source venv/bin/activate
```

3. **Install dependencies**:

```bash
pip install -r requirements.txt
```

4. **Set up MySQL database**:

- Create a database named `minipractice`
- Update the database credentials in `app.py`

The application will automatically create the necessary tables on first run.

## Usage

- **Run the application**:

  ```bash
  python app.py
  ```

- Before using the app, **you must create a user in the `users` table to log in**, connecting to your `MySQL` database and run:
  ```sql
      INSERT INTO users (email, password)
      VALUES ('your_email@example.com', 'yourpassword');
  ```
- **Open your browser**:

1. **Log in**: http://127.0.0.1:5000/login
2. **Dashboard**: http://127.0.0.1:5000/
3. ** Patients list**: http://127.0.0.1:5000/patients
4. **Sessions**: http://127.0.0.1:5000/sessions
5. **Calendar view**: http://127.0.0.1:5000/calendar
6. **Log out**: http://127.0.0.1:5000/logout

## Quick Demo

- Click a date on the calendar to create a new session
- Drag and drop sessions to reschedule
- Sessions that overlap are automatically blocked
- Export all sessions to CSV from the sessions page

## Autor

Julia Valeria Vignola Sánchez
