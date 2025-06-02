from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from models import db, Patient, Appointment, Doctor, Department
from forms import BookForm
from datetime import date, timedelta

patient_bp = Blueprint('patient', __name__)

def patient_required(f):
    @login_required
    def decorated(*args, **kwargs):
        if current_user.role != 'patient':
            flash('Access denied!', 'danger')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    decorated.__name__ = f.__name__
    return decorated

@patient_bp.route('/dashboard')
@patient_required
def dashboard():
    current_patient = Patient.query.filter_by(user_id=current_user.id, is_active=True).first()
    if not current_patient:
        flash('Account inactive!', 'danger')
        return redirect(url_for('auth.logout'))

    # Upcoming appointments
    upcoming = Appointment.query.filter_by(patient_id=current_patient.id, status='booked')\
                                .order_by(Appointment.date).all()

    # All departments and their doctors with availability as TEXT
    departments = Department.query.all()
    doctors_by_dept = {}
    for dept in departments:
        doctors = Doctor.query.filter_by(department_id=dept.id).all()
        doctors_list = []
        for doc in doctors:
            doctors_list.append({
                'id': doc.id,
                'username': doc.user.username,
                'specialization': doc.specialization,
                'availability': doc.availability or "Not specified"
            })
        doctors_by_dept[dept.id] = doctors_list

    return render_template('patient/dashboard.html',
                         upcoming=upcoming,
                         departments=departments,
                         doctors_by_dept=doctors_by_dept)


@patient_bp.route('/book', methods=['GET', 'POST'])
@patient_required
def book_appointment():
    patient = Patient.query.filter_by(user_id=current_user.id).first()
    form = BookForm()

    # Populate doctors with availability shown
    form.doctor_id.choices = [(d.id, f"{d.user.username} - {d.specialization} ({d.availability})") 
                              for d in Doctor.query.all()]

    if form.validate_on_submit():
        # WTForms works — use form data
        conflict = Appointment.query.filter_by(
            doctor_id=form.doctor_id.data,
            date=form.date.data,
            time=form.time.data,
            status='booked'
        ).first()

        if conflict:
            flash('This slot is already booked!', 'danger')
        else:
            apt = Appointment(
                patient_id=patient.id,
                doctor_id=form.doctor_id.data,
                date=form.date.data,
                time=form.time.data,
                status='booked'
            )
            db.session.add(apt)
            db.session.commit()
            flash('Appointment booked successfully!', 'success')
            return redirect(url_for('patient.dashboard'))

    # Pre-fill tomorrow
    form.date.data = date.today() + timedelta(days=1)

    return render_template('patient/book.html', form=form)

@patient_bp.route('/appointments/<int:id>/cancel')
@patient_required
def cancel_appointment(id):
    app = Appointment.query.get_or_404(id)
    current_patient = Patient.query.filter_by(user_id=current_user.id).first()
    if app.patient_id == current_patient.id and app.status == 'booked':
        app.status = 'cancelled'
        db.session.commit()
        flash('Appointment cancelled!', 'success')
    return redirect(url_for('patient.dashboard'))


@patient_bp.route('/history')
@patient_required
def history():
    current_patient = Patient.query.filter_by(user_id=current_user.id).first()
    appointments = Appointment.query.filter_by(patient_id=current_patient.id)\
                                    .order_by(Appointment.date.desc()).all()
    return render_template('patient/history.html', appointments=appointments)


@patient_bp.route('/profile', methods=['GET', 'POST'])
@patient_required
def edit_profile():
    from forms import RegisterForm
    current_patient = Patient.query.filter_by(user_id=current_user.id).first()
    form = RegisterForm(obj=current_patient.user)
    form.submit.label.text = 'Update Profile'

    if form.validate_on_submit():
        current_patient.user.username = form.username.data
        current_patient.user.email = form.email.data
        current_patient.contact = form.contact.data
        current_patient.address = form.address.data
        if form.password.data:
            current_patient.user.set_password(form.password.data)
        db.session.commit()
        flash('Profile updated!', 'success')
        return redirect(url_for('patient.dashboard'))

    # Pre-fill form
    form.username.data = current_patient.user.username
    form.email.data = current_patient.user.email
    form.contact.data = current_patient.contact
    form.address.data = current_patient.address

    return render_template('patient/profile.html', form=form)