from app import create_app
from models import db, User, Department, Doctor, Patient
from datetime import date
from dateutil.relativedelta import relativedelta

app = create_app()
with app.app_context():
    db.create_all()

    # Create Admin
    if not User.query.filter_by(username='admin').first():
        admin = User(username='admin', email='admin@hospital.com', role='admin')
        admin.set_password('admin123')
        db.session.add(admin)
        db.session.commit()

    # Seed Departments
    depts = [
        Department(name='Cardiology', description='Heart care'),
        Department(name='Neurology', description='Brain care')
    ]
    for dept in depts:
        if not Department.query.filter_by(name=dept.name).first():
            db.session.add(dept)
    db.session.commit()

    # Seed Doctors (availability pre-set)
    if not Doctor.query.first():
        doc_users = []
        for i in range(3):
            user = User(username=f'doc{i}', email=f'doc{i}@hospital.com', role='doctor')
            user.set_password('docpass')
            db.session.add(user)
            db.session.commit()
            doc_users.append(user)
        doctors = [
            Doctor(
                user_id=doc_users[0].id, 
                department_id=1, 
                specialization='Cardiologist',
                availability='Monday to Friday, 9:00 AM - 5:00 PM'
            ),
            Doctor(
                user_id=doc_users[1].id, 
                department_id=2, 
                specialization='Neurologist',
                availability='Tuesday & Thursday, 10:00 AM - 4:00 PM'
            ),
            Doctor(
                user_id=doc_users[2].id, 
                department_id=1, 
                specialization='General Physician',
                availability='Mon, Wed, Fri: 2:00 PM - 6:00 PM'
            )
    ]
        for doc in doctors:
            db.session.add(doc)
        db.session.commit()

    # Seed Patients
    if not Patient.query.first():
        pat_users = []
        for i in range(2):
            user = User(username=f'pat{i}', email=f'pat{i}@hospital.com', role='patient')
            user.set_password('patpass')
            db.session.add(user)
            db.session.commit()
            pat_users.append(user)

        patients = [
            Patient(user_id=pat_users[0].id, contact='1234567890', address='123 Main St'),
            Patient(user_id=pat_users[1].id, contact='0987654321', address='456 Oak Ave')
        ]
        for pat in patients:
            db.session.add(pat)
        db.session.commit()
    
print("DB initialized!")