from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, SubmitField, DateField, TimeField, FileField
from wtforms.validators import DataRequired, Length, Optional, URL
from datetime import datetime

class EventForm(FlaskForm):
    title = StringField('Event Title', validators=[DataRequired(), Length(max=100)])
    description = TextAreaField('Description', validators=[DataRequired(), Length(max=500)])
    date = DateField('Date', validators=[DataRequired()], default=datetime.utcnow)
    time = TimeField('Time', validators=[DataRequired()], default=datetime.utcnow)
    submit = SubmitField('Save Event')


class TeacherProfileForm(FlaskForm):
    """Form for teacher profile settings."""
    contact_phone = StringField('Contact Phone', validators=[
        Length(max=20, message='Phone number is too long'),
        Optional()
    ])
    
    bio = TextAreaField('Biography', validators=[
        Length(max=1000, message='Biography is too long'),
        Optional()
    ])
    
    office_hours = StringField('Office Hours', validators=[
        Length(max=100, message='Office hours text is too long'),
        Optional()
    ])
    
    website_url = StringField('Website URL', validators=[
        URL(message='Please enter a valid URL'),
        Optional(),
        Length(max=255)
    ])
    
    calendar_embed_code = TextAreaField('Calendar Embed Code', validators=[
        Optional(),
        Length(max=2000, message='Embed code is too long')
    ])
    
    avatar = FileField('Profile Picture')
    
    submit = SubmitField('Update Profile')
