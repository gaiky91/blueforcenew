"""
User-specific forms for service requests and profile management
"""

from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, SelectField, DateField, TimeField, IntegerField, HiddenField
from wtforms.validators import DataRequired, Length, Optional, NumberRange
from app.models.category import Category

class ServiceRequestForm(FlaskForm):
    """Form for creating service requests."""
    
    vendor_id = HiddenField('Vendor ID', validators=[DataRequired()])
    category_id = SelectField('Service Category',
                             coerce=int,
                             validators=[DataRequired()])
    service_description = TextAreaField('Service Description',
                                      validators=[DataRequired(), Length(10, 1000)])
    requested_date = DateField('Preferred Date',
                              validators=[Optional()])
    requested_time = TimeField('Preferred Time',
                              validators=[Optional()])
    
    def __init__(self, vendor_categories=None, *args, **kwargs):
        super(ServiceRequestForm, self).__init__(*args, **kwargs)
        
        if vendor_categories:
            # Show only categories offered by the selected vendor
            self.category_id.choices = [
                (vc.category_id, vc.category.category_name) 
                for vc in vendor_categories
            ]
        else:
            # Show all active categories
            self.category_id.choices = [
                (cat.category_id, cat.category_name) 
                for cat in Category.query.filter_by(is_active=True).all()
            ]

class ReviewForm(FlaskForm):
    """Form for adding reviews and ratings."""
    
    rating = SelectField('Rating',
                        choices=[
                            (5, '5 - Excellent'),
                            (4, '4 - Very Good'),
                            (3, '3 - Good'),
                            (2, '2 - Fair'),
                            (1, '1 - Poor')
                        ],
                        coerce=int,
                        validators=[DataRequired()])
    review_text = TextAreaField('Review',
                               validators=[Optional(), Length(0, 1000)])

class ProfileUpdateForm(FlaskForm):
    """Form for updating user profile."""
    
    username = StringField('Username', 
                          validators=[DataRequired(), Length(3, 20)])
    email = StringField('Email', 
                       validators=[DataRequired(), Length(1, 64)])
    phone = StringField('Phone Number', 
                       validators=[Optional(), Length(0, 20)])

class SearchForm(FlaskForm):
    """Form for searching vendors and services."""
    
    search_query = StringField('Search', 
                              validators=[Optional(), Length(0, 100)])
    category_id = SelectField('Category',
                             coerce=int,
                             validators=[Optional()])
    location = StringField('Location',
                          validators=[Optional(), Length(0, 100)])
    
    def __init__(self, *args, **kwargs):
        super(SearchForm, self).__init__(*args, **kwargs)
        # Populate category choices
        self.category_id.choices = [(0, 'All Categories')] + [
            (cat.category_id, cat.category_name) 
            for cat in Category.query.filter_by(is_active=True).all()
        ]

class ContactVendorForm(FlaskForm):
    """Form for contacting vendors directly."""
    
    subject = StringField('Subject', 
                         validators=[DataRequired(), Length(1, 100)])
    message = TextAreaField('Message',
                           validators=[DataRequired(), Length(10, 1000)])
    contact_phone = StringField('Your Phone Number',
                               validators=[Optional(), Length(0, 20)])

class BookingUpdateForm(FlaskForm):
    """Form for updating booking details."""
    
    service_description = TextAreaField('Service Description',
                                      validators=[DataRequired(), Length(10, 1000)])
    requested_date = DateField('Preferred Date',
                              validators=[Optional()])
    requested_time = TimeField('Preferred Time',
                              validators=[Optional()])