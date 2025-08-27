"""
Authentication forms for login and registration
"""

from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, BooleanField, SelectField, TextAreaField
from wtforms.validators import DataRequired, Email, Length, EqualTo, ValidationError
from app.models.user import User
from app.models.category import Category

class LoginForm(FlaskForm):
    """Login form."""
    
    username_or_email = StringField('Username or Email', 
                                   validators=[DataRequired(), Length(1, 64)])
    password = PasswordField('Password', validators=[DataRequired()])
    remember_me = BooleanField('Remember Me')

class UserRegistrationForm(FlaskForm):
    """User registration form."""
    
    username = StringField('Username', 
                          validators=[DataRequired(), Length(3, 20)])
    email = StringField('Email', 
                       validators=[DataRequired(), Email(), Length(1, 64)])
    phone = StringField('Phone Number', 
                       validators=[Length(0, 20)])
    password = PasswordField('Password', 
                            validators=[DataRequired(), Length(8, 128)])
    password2 = PasswordField('Confirm Password',
                             validators=[DataRequired(), 
                                       EqualTo('password', message='Passwords must match')])
    
    def validate_username(self, username):
        """Validate username is unique."""
        user = User.query.filter_by(username=username.data).first()
        if user:
            raise ValidationError('Username already exists. Please choose a different one.')
    
    def validate_email(self, email):
        """Validate email is unique."""
        user = User.query.filter_by(email=email.data).first()
        if user:
            raise ValidationError('Email already registered. Please choose a different one.')

class VendorRegistrationForm(FlaskForm):
    """Vendor registration form."""
    
    username = StringField('Username', 
                          validators=[DataRequired(), Length(3, 20)])
    email = StringField('Email', 
                       validators=[DataRequired(), Email(), Length(1, 64)])
    phone = StringField('Phone Number', 
                       validators=[Length(0, 20)])
    password = PasswordField('Password', 
                            validators=[DataRequired(), Length(8, 128)])
    password2 = PasswordField('Confirm Password',
                             validators=[DataRequired(), 
                                       EqualTo('password', message='Passwords must match')])
    
    # Business information
    business_name = StringField('Business Name', 
                               validators=[DataRequired(), Length(1, 200)])
    business_description = TextAreaField('Business Description',
                                       validators=[Length(0, 1000)])
    business_address = TextAreaField('Business Address',
                                   validators=[Length(0, 500)])
    primary_category_id = SelectField('Primary Service Category',
                                    coerce=int,
                                    validators=[DataRequired()])
    
    def __init__(self, *args, **kwargs):
        super(VendorRegistrationForm, self).__init__(*args, **kwargs)
        # Populate category choices
        self.primary_category_id.choices = [(0, 'Select a category')] + [
            (cat.category_id, cat.category_name) 
            for cat in Category.query.filter_by(is_active=True).all()
        ]
    
    def validate_username(self, username):
        """Validate username is unique."""
        user = User.query.filter_by(username=username.data).first()
        if user:
            raise ValidationError('Username already exists. Please choose a different one.')
    
    def validate_email(self, email):
        """Validate email is unique."""
        user = User.query.filter_by(email=email.data).first()
        if user:
            raise ValidationError('Email already registered. Please choose a different one.')
    
    def validate_primary_category_id(self, primary_category_id):
        """Validate category selection."""
        if primary_category_id.data == 0:
            raise ValidationError('Please select a primary service category.')

class PasswordResetRequestForm(FlaskForm):
    """Password reset request form."""
    
    email = StringField('Email', 
                       validators=[DataRequired(), Email(), Length(1, 64)])

class PasswordResetForm(FlaskForm):
    """Password reset form."""
    
    password = PasswordField('New Password', 
                            validators=[DataRequired(), Length(8, 128)])
    password2 = PasswordField('Confirm New Password',
                             validators=[DataRequired(), 
                                       EqualTo('password', message='Passwords must match')])