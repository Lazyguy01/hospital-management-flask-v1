from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField, SelectField, TextAreaField, DateField, TimeField
from wtforms.validators import DataRequired, Email, Length, EqualTo, Optional
from wtforms import StringField, SelectField, DateField, SubmitField
from wtforms.validators import DataRequired
from datetime import date, timedelta

class LoginForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired()])
    password = PasswordField('Password', validators=[DataRequired()])
    submit = SubmitField('Login')

class RegisterForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired(), Length(min=4)])
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired(), Length(min=6)])
    confirm_password = PasswordField('Confirm Password', validators=[DataRequired(), EqualTo('password')])
    contact = StringField('Contact', validators=[Optional(), Length(min=10, max=15)])
    address = TextAreaField('Address', validators=[Optional()])
    submit = SubmitField('Register')

class DoctorForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired()])
    email = StringField('Email', validators=[DataRequired(), Email()])
    specialization = StringField('Specialization', validators=[DataRequired()])
    department = SelectField('Department', coerce=int, validators=[DataRequired()])
    submit = SubmitField('Add Doctor')

class SearchForm(FlaskForm):
    query = StringField('Search by Name/Specialization/Contact', validators=[DataRequired()])
    submit = SubmitField('Search')

class BookForm(FlaskForm):
    doctor_id = SelectField('Doctor', coerce=int, validators=[DataRequired()])
    date = DateField('Date', validators=[DataRequired()], default=date.today() + timedelta(days=1))
    time = StringField('Time', validators=[DataRequired()])
    submit = SubmitField('Book Appointment')

class TreatmentForm(FlaskForm):
    diagnosis = TextAreaField('Diagnosis', validators=[DataRequired()])
    prescription = TextAreaField('Prescription', validators=[DataRequired()])
    notes = TextAreaField('Notes', validators=[Optional()])
    submit = SubmitField('Complete Appointment')

class DoctorForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired()])
    email = StringField('Email', validators=[DataRequired(), Email()])
    specialization = StringField('Specialization', validators=[DataRequired()])
    availability = StringField('Availability (e.g. Mon-Fri 9AM-5PM)', 
                              validators=[DataRequired()], 
                              default="Mon-Fri 9AM-5PM")
    
    
    department_id = SelectField('Department', coerce=int, validators=[DataRequired()])

    submit = SubmitField('Save Doctor')