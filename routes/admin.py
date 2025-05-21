from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from models import db, Doctor, Department, Appointment, Patient, User
from forms import DoctorForm, SearchForm
from datetime import date, timedelta

admin_bp = Blueprint('admin', __name__)

def admin_required(f):
    @login_required
    def decorated(*args, **kwargs):
        if current_user.role != 'admin':
            flash('Access denied!', 'danger')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    decorated.__name__ = f.__name__
    return decorated

@admin_bp.route('/dashboard')
@admin_required
def dashboard():
    total_doctors = Doctor.query.count()
    total_patients = Patient.query.filter_by(is_active=True).count()
    total_appointments = Appointment.query.count()
    statuses = db.session.query(Appointment.status, db.func.count(Appointment.id)).group_by(Appointment.status).all()
    status_data = {s[0]: s[1] for s in statuses}
    return render_template('admin/dashboard.html', totals={'doctors': total_doctors, 'patients': total_patients, 'appointments': total_appointments}, status_data=status_data)

@admin_bp.route('/doctors', methods=['GET', 'POST'])
@admin_required
def manage_doctors():
    form = DoctorForm()
    
    # Populate department dropdown
    form.department_id.choices = [(d.id, d.name) for d in Department.query.all()]

    if form.validate_on_submit():
        # Create User first
        user = User(
            username=form.username.data,
            email=form.email.data,
            role='doctor'
        )
        user.set_password('docpass')  # Default password
        db.session.add(user)
        db.session.flush()  # To get user.id

        # Create Doctor with CORRECT field names
        doctor = Doctor(
            user_id=user.id,
            department_id=form.department_id.data,        # FIXED: was form.department.data
            specialization=form.specialization.data,
            availability=form.availability.data            # Now saving availability text
        )
        db.session.add(doctor)
        db.session.commit()

        flash(f'Doctor {form.username.data} added successfully!', 'success')
        return redirect(url_for('admin.manage_doctors'))

    # Load all doctors for display
    doctors = Doctor.query.join(User).all()
    return render_template('admin/doctors.html', form=form, doctors=doctors)

@admin_bp.route('/doctors/update/<int:id>', methods=['GET', 'POST'])
@admin_required
def update_doctor(id):
    doctor = Doctor.query.get_or_404(id)
    form = DoctorForm(obj=doctor.user)  # Simplified
    if form.validate_on_submit():
        doctor.specialization = form.specialization.data
        doctor.department_id = form.department.data
        doctor.user.email = form.email.data
        db.session.commit()
        flash('Updated!', 'success')
        return redirect(url_for('admin.manage_doctors'))
    return render_template('admin/update_doctor.html', form=form, doctor=doctor)

@admin_bp.route('/doctors/delete/<int:id>')
@admin_required
def delete_doctor(id):
    doctor = Doctor.query.get_or_404(id)
    db.session.delete(doctor)
    db.session.delete(doctor.user)
    db.session.commit()
    flash('Deleted!', 'success')
    return redirect(url_for('admin.manage_doctors'))

@admin_bp.route('/appointments')
@admin_required
def all_appointments():
    appointments = Appointment.query.order_by(Appointment.date.desc()).all()
    return render_template('admin/appointments.html', appointments=appointments)

@admin_bp.route('/search', methods=['GET', 'POST'])
@admin_required
def search():
    form = SearchForm()
    results = {'patients': [], 'doctors': []}
    if form.validate_on_submit():
        query = form.query.data.lower()
        results['patients'] = Patient.query.join(User).filter(
            User.username.ilike(f'%{query}%') | Patient.contact.ilike(f'%{query}%')
        ).all()
        results['doctors'] = Doctor.query.join(User).filter(
            User.username.ilike(f'%{query}%') | Doctor.specialization.ilike(f'%{query}%')
        ).all()
    return render_template('admin/search.html', form=form, results=results)

@admin_bp.route('/blacklist/<int:id>/<string:type_>')
@admin_required
def blacklist(id, type_):
    if type_ == 'patient':
        pat = Patient.query.get_or_404(id)
        pat.is_active = False
        db.session.commit()
        flash('Patient blacklisted!', 'success')
    elif type_ == 'doctor':
        doc = Doctor.query.get_or_404(id)
        db.session.delete(doc)
        db.session.delete(doc.user)
        db.session.commit()
        flash('Doctor removed!', 'success')
    return redirect(url_for('admin.dashboard'))