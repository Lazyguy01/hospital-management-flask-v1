from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from models import db, Doctor, Appointment, Patient, Treatment
from forms import TreatmentForm
from datetime import date, timedelta

doctor_bp = Blueprint('doctor', __name__)

def doctor_required(f):
    @login_required
    def decorated(*args, **kwargs):
        if current_user.role != 'doctor':
            flash('Access denied!', 'danger')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    decorated.__name__ = f.__name__
    return decorated


@doctor_bp.route('/dashboard')
@doctor_required
def dashboard():
    # Get the current doctor's record
    current_doctor = Doctor.query.filter_by(user_id=current_user.id).first()
    
    if not current_doctor:
        flash('Doctor profile not found!', 'danger')
        return redirect(url_for('auth.logout'))

    # THIS IS THE CORRECT QUERY — shows ALL booked appointments for this doctor
    upcoming = Appointment.query.filter_by(
        doctor_id=current_doctor.id,
        status='booked'
    ).order_by(Appointment.date.asc(), Appointment.time.asc()).all()

    # Get completed appointments for history
    completed = Appointment.query.filter_by(
        doctor_id=current_doctor.id,
        status='completed'
    ).order_by(Appointment.date.desc()).all()

    return render_template(
        'doctor/dashboard.html',
        doctor=current_doctor,
        upcoming=upcoming,
        completed=completed
    )

@doctor_bp.route('/appointments/<int:id>/complete', methods=['GET', 'POST'])
@doctor_required
def complete_appointment(id):
    app = Appointment.query.get_or_404(id)
    current_doctor = Doctor.query.filter_by(user_id=current_user.id).first()
    if app.doctor_id != current_doctor.id:
        flash('Access denied!', 'danger')
        return redirect(url_for('doctor.dashboard'))
    form = TreatmentForm()
    if form.validate_on_submit():
        app.status = 'completed'
        treatment = Treatment(
            appointment_id=id,
            diagnosis=form.diagnosis.data,
            prescription=form.prescription.data,
            notes=form.notes.data
        )
        db.session.add(treatment)
        db.session.commit()
        flash('Appointment completed!', 'success')
        return redirect(url_for('doctor.dashboard'))
    return render_template('doctor/complete.html', form=form, appointment=app)

@doctor_bp.route('/appointments/<int:id>/cancel', methods=['POST'])
@doctor_required
def cancel_appointment(id):
    app = Appointment.query.get_or_404(id)
    current_doctor = Doctor.query.filter_by(user_id=current_user.id).first()
    if app.doctor_id == current_doctor.id:
        app.status = 'cancelled'
        db.session.commit()
        flash('Cancelled!', 'success')
    return redirect(url_for('doctor.dashboard'))

@doctor_bp.route('/patient/<int:pat_id>/history')
@doctor_required
def patient_history(pat_id):
    current_doctor = Doctor.query.filter_by(user_id=current_user.id).first()
    history = db.session.query(Treatment).join(Appointment).filter(
        Appointment.patient_id == pat_id, Appointment.doctor_id == current_doctor.id
    ).all()
    patient = Patient.query.get(pat_id)
    return render_template('doctor/patient_history.html', history=history, patient=patient)

@doctor_bp.route('/availability', methods=['GET', 'POST'])
@doctor_required
def update_availability():
    # Simplified: Display current, form to update (but no JS, so static list)
    current_doctor = Doctor.query.filter_by(user_id=current_user.id).first()
    # Render form for next 7 days times
    return render_template('doctor/availability.html', doctor=current_doctor)

@doctor_bp.route('/save_availability', methods=['POST'])
def save_doctor_availability():
    doctor = Doctor.query.filter_by(user_id=current_user.id).first()
    if doctor:
        doctor.availability = request.form['availability']
        db.session.commit()
        flash('Availability updated successfully!', 'success')
    else:
        flash('Doctor profile not found!', 'danger')
    return redirect(url_for('doctor.dashboard'))