from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user
from models import db, User, Patient  # FIXED: Added Patient import (kills linter)
from forms import LoginForm, RegisterForm

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        if current_user.role == 'patient':
            return redirect(url_for('patient.dashboard'))
        elif current_user.role == 'doctor':
            return redirect(url_for('doctor.dashboard'))
        elif current_user.role == 'admin':
            return redirect(url_for('admin.dashboard'))
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()
        if user and user.check_password(form.password.data):
            login_user(user)
            flash('Logged in successfully!', 'success')
            if user.role == 'patient':
                return redirect(url_for('patient.dashboard'))
            elif user.role == 'doctor':
                return redirect(url_for('doctor.dashboard'))
            elif user.role == 'admin':
                return redirect(url_for('admin.dashboard'))
        flash('Invalid credentials!', 'danger')
    return render_template('login.html', form=form)

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    # Public for patient self-reg; admin-only for adding (but allow all for demo)
    if current_user.is_authenticated and current_user.role != 'admin':
        flash('Access denied! Only patients/admins can register.', 'danger')
        return redirect(url_for('auth.login'))
    form = RegisterForm()
    if form.validate_on_submit():
        # Uniqueness checks
        if User.query.filter_by(username=form.username.data).first():
            flash('Username taken!', 'danger')
            return render_template('register.html', form=form)
        if User.query.filter_by(email=form.email.data).first():
            flash('Email taken!', 'danger')
            return render_template('register.html', form=form)
        user = User(username=form.username.data, email=form.email.data, role='patient')
        user.set_password(form.password.data)
        db.session.add(user)
        db.session.commit()
        patient = Patient(user_id=user.id, contact=form.contact.data or '', address=form.address.data or '')  # FIXED: Patient now defined via import
        db.session.add(patient)
        db.session.commit()
        flash('Patient registered! Please login.', 'success')
        return redirect(url_for('auth.login'))
    return render_template('register.html', form=form)

@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Logged out!', 'info')
    return redirect(url_for('auth.login'))