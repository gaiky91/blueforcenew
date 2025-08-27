"""
Custom validators for form validation
"""

import re
from wtforms.validators import ValidationError

def validate_phone(form, field):
    """Validate phone number format."""
    if field.data:
        # Remove spaces, dashes, and parentheses
        phone = re.sub(r'[\s\-\(\)]', '', field.data)
        
        # Check if it's a valid phone number (basic validation)
        if not re.match(r'^\+?[\d]{10,15}$', phone):
            raise ValidationError('Please enter a valid phone number.')

def validate_business_name(form, field):
    """Validate business name."""
    if field.data:
        # Check for minimum length
        if len(field.data.strip()) < 2:
            raise ValidationError('Business name must be at least 2 characters long.')
        
        # Check for valid characters (letters, numbers, spaces, and common business characters)
        if not re.match(r'^[a-zA-Z0-9\s\.\-\&\,\'\"]+$', field.data):
            raise ValidationError('Business name contains invalid characters.')

def validate_username(form, field):
    """Validate username format."""
    if field.data:
        # Check for valid username (letters, numbers, underscore, hyphen)
        if not re.match(r'^[a-zA-Z0-9_\-]+$', field.data):
            raise ValidationError('Username can only contain letters, numbers, underscore, and hyphen.')
        
        # Check length
        if len(field.data) < 3:
            raise ValidationError('Username must be at least 3 characters long.')

def validate_password_strength(form, field):
    """Validate password strength."""
    password = field.data
    if password:
        errors = []
        
        # Check minimum length
        if len(password) < 8:
            errors.append('at least 8 characters')
        
        # Check for uppercase letter
        if not re.search(r'[A-Z]', password):
            errors.append('one uppercase letter')
        
        # Check for lowercase letter
        if not re.search(r'[a-z]', password):
            errors.append('one lowercase letter')
        
        # Check for digit
        if not re.search(r'\d', password):
            errors.append('one number')
        
        # Check for special character
        if not re.search(r'[!@#$%^&*()_+\-=\[\]{};\':"\\|,.<>\?]', password):
            errors.append('one special character')
        
        if errors:
            error_msg = f"Password must contain {', '.join(errors)}."
            raise ValidationError(error_msg)

def validate_rating(form, field):
    """Validate rating value."""
    if field.data is not None:
        if not isinstance(field.data, int) or field.data < 1 or field.data > 5:
            raise ValidationError('Rating must be between 1 and 5.')

def validate_amount(form, field):
    """Validate monetary amount."""
    if field.data is not None:
        if field.data < 0:
            raise ValidationError('Amount cannot be negative.')
        
        # Check for reasonable maximum (adjust as needed)
        if field.data > 999999.99:
            raise ValidationError('Amount is too large.')

def validate_description_length(min_length=10):
    """Factory function for validating description minimum length."""
    def validator(form, field):
        if field.data and len(field.data.strip()) < min_length:
            raise ValidationError(f'Description must be at least {min_length} characters long.')
    return validator

def validate_no_html(form, field):
    """Validate that field doesn't contain HTML tags."""
    if field.data:
        # Basic HTML tag detection
        if re.search(r'<[^>]+>', field.data):
            raise ValidationError('HTML tags are not allowed.')

def validate_future_date(form, field):
    """Validate that date is not in the past."""
    if field.data:
        from datetime import date
        if field.data < date.today():
            raise ValidationError('Date cannot be in the past.')

def validate_business_hours(form, field):
    """Validate time is within business hours."""
    if field.data:
        from datetime import time
        # Business hours: 8 AM to 8 PM
        if field.data < time(8, 0) or field.data > time(20, 0):
            raise ValidationError('Time must be between 8:00 AM and 8:00 PM.')