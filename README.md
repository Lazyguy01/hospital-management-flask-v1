# Hospital Management System (Flask V1)

Full-stack, role-based Hospital Management System built with Flask, SQLAlchemy, Flask-Login, and server-rendered Jinja2 templates.

## Features
- **Admin Portal:** Manage doctors, departments, patient records, search, and appointments
- **Doctor Portal:** View assigned appointments, update patient visit history, and manage availability
- **Patient Portal:** Register, browse doctors by specialization, book/cancel appointments, and track medical history
- **REST Endpoints:** JSON endpoints under `routes/api.py`

## Setup & Run
```bash
pip install -r requirements.txt
python init_db.py
python app.py
```
