from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, BooleanField, SubmitField, SelectField, ValidationError
from wtforms.validators import DataRequired, Email, EqualTo, Length, Optional
from app.models import User, School

class LoginForm(FlaskForm):
    username = StringField('Username or Email', validators=[DataRequired()], 
                         render_kw={"placeholder": "Enter your username or email"})
    password = PasswordField('Password', validators=[DataRequired()],
                           render_kw={"placeholder": "Enter your password"})
    remember_me = BooleanField('Remember me')
    submit = SubmitField('Sign In', render_kw={"class": "btn btn-primary w-100 py-2"})

class RegistrationForm(FlaskForm):
    username = StringField('Username', validators=[
        DataRequired(),
        Length(min=4, max=25, message='Username must be between 4 and 25 characters long')
    ], render_kw={"placeholder": "Choose a username"})
    
    email = StringField('Email', validators=[
        DataRequired(),
        Email(message='Please enter a valid email address')
    ], render_kw={"placeholder": "your.email@example.com"})
    
    password = PasswordField('Password', validators=[
        DataRequired(),
        Length(min=8, message='Password must be at least 8 characters long')
    ], render_kw={"placeholder": "Create a strong password"})
    
    password2 = PasswordField('Confirm Password', validators=[
        DataRequired(),
        EqualTo('password', message='Passwords must match')
    ], render_kw={"placeholder": "Retype your password"})
    
    role = SelectField('I am a', choices=[
        ('student', 'Student'),
        ('teacher', 'Teacher')
    ], validators=[DataRequired()])
    
    school = SelectField('School', coerce=int, validators=[Optional()], 
                        render_kw={"class": "form-select"})
    
    submit = SubmitField('Create Account', render_kw={"class": "btn btn-primary w-100 py-2"})

    def __init__(self, *args, **kwargs):
        super(RegistrationForm, self).__init__(*args, **kwargs)
        # Set school choices dynamically
        schools = School.query.order_by(School.name).all()
        self.school.choices = [(s.id, s.name) for s in schools]
        self.school.choices.insert(0, (0, 'Select School (required for teachers)'))

    def validate_username(self, username):
        user = User.query.filter_by(username=username.data).first()
        if user is not None:
            raise ValidationError('This username is already taken. Please choose another one.')
    
    def validate_email(self, email):
        user = User.query.filter_by(email=email.data).first()
        if user is not None:
            raise ValidationError('This email is already registered. Please use a different one or log in.')

    def validate_school(self, school):
        if self.role.data == 'teacher' and (not school.data or school.data == 0):
            raise ValidationError('Teachers must select a school.')
