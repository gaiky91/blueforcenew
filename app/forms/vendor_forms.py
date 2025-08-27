"""
Vendor-specific forms for employee and category management
"""

from flask_wtf import FlaskForm
from wtforms import StringField, SelectField, TextAreaField, DecimalField, HiddenField
from wtforms.validators import DataRequired, Length, Email, Optional, NumberRange
from app.models.category import Category

class EmployeeForm(FlaskForm):
    """Form for adding/editing employees."""
    
    emp_name = StringField('Employee Name', 
                          validators=[DataRequired(), Length(1, 100)])
    category_id = SelectField('Category', 
                             coerce=int,
                             validators=[Optional()])
    phone = StringField('Phone Number', 
                       validators=[Optional(), Length(0, 20)])
    email = StringField('Email', 
                       validators=[Optional(), Email(), Length(0, 100)])
    
    def __init__(self, *args, **kwargs):
        super(EmployeeForm, self).__init__(*args, **kwargs)
        # Populate category choices
        self.category_id.choices = [(0, 'No specific category')] + [
            (cat.category_id, cat.category_name) 
            for cat in Category.query.filter_by(is_active=True).all()
        ]

class CategoryForm(FlaskForm):
    """Form for adding new categories."""
    
    category_name = StringField('Category Name', 
                               validators=[DataRequired(), Length(1, 100)])
    description = TextAreaField('Description',
                               validators=[Optional(), Length(0, 500)])

class ServiceRequestUpdateForm(FlaskForm):
    """Form for updating service request status and details."""
    
    status = SelectField('Status',
                        choices=[
                            ('initiated', 'Pending'),
                            ('accepted', 'Accepted'),
                            ('in_progress', 'In Progress'),
                            ('completed', 'Completed'),
                            ('cancelled', 'Cancelled')
                        ],
                        validators=[DataRequired()])
    total_amount = DecimalField('Total Amount',
                               validators=[Optional(), NumberRange(min=0)],
                               places=2)
    notes = TextAreaField('Notes',
                         validators=[Optional(), Length(0, 500)])

class VendorProfileForm(FlaskForm):
    """Form for updating vendor profile."""
    
    business_name = StringField('Business Name', 
                               validators=[DataRequired(), Length(1, 200)])
    business_description = TextAreaField('Business Description',
                                       validators=[Optional(), Length(0, 1000)])
    business_address = TextAreaField('Business Address',
                                   validators=[Optional(), Length(0, 500)])
    primary_category_id = SelectField('Primary Service Category',
                                    coerce=int,
                                    validators=[DataRequired()])
    
    def __init__(self, *args, **kwargs):
        super(VendorProfileForm, self).__init__(*args, **kwargs)
        # Populate category choices
        self.primary_category_id.choices = [
            (cat.category_id, cat.category_name) 
            for cat in Category.query.filter_by(is_active=True).all()
        ]

class VendorCategoryForm(FlaskForm):
    """Form for managing vendor categories."""
    
    category_ids = SelectField('Add Category',
                              coerce=int,
                              validators=[DataRequired()])
    
    def __init__(self, vendor_categories=None, *args, **kwargs):
        super(VendorCategoryForm, self).__init__(*args, **kwargs)
        
        # Get categories not already assigned to vendor
        assigned_category_ids = [vc.category_id for vc in vendor_categories] if vendor_categories else []
        
        available_categories = Category.query.filter(
            Category.is_active == True,
            ~Category.category_id.in_(assigned_category_ids)
        ).all()
        
        self.category_ids.choices = [(0, 'Select a category')] + [
            (cat.category_id, cat.category_name) 
            for cat in available_categories
        ]