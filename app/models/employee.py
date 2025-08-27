"""
Employee model for vendor employee management
"""

from datetime import datetime
from app import db

class Employee(db.Model):
    """Employee model for vendor employees."""
    
    __tablename__ = 'employees'
    
    emp_id = db.Column(db.Integer, primary_key=True)
    emp_name = db.Column(db.String(100), nullable=False)
    vendor_id = db.Column(db.Integer, db.ForeignKey('vendor_profiles.vendor_id'), 
                         nullable=False)
    category_id = db.Column(db.Integer, db.ForeignKey('categories.category_id'))
    phone = db.Column(db.String(20))
    email = db.Column(db.String(100))
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __init__(self, emp_name, vendor_id, category_id=None, phone=None, email=None):
        self.emp_name = emp_name
        self.vendor_id = vendor_id
        self.category_id = category_id
        self.phone = phone
        self.email = email
    
    def deactivate(self):
        """Deactivate employee."""
        self.is_active = False
    
    def activate(self):
        """Activate employee."""
        self.is_active = True
    
    def update_info(self, emp_name=None, category_id=None, phone=None, email=None):
        """Update employee information."""
        if emp_name:
            self.emp_name = emp_name
        if category_id is not None:
            self.category_id = category_id
        if phone is not None:
            self.phone = phone
        if email is not None:
            self.email = email
    
    def to_dict(self):
        """Convert employee object to dictionary."""
        return {
            'emp_id': self.emp_id,
            'emp_name': self.emp_name,
            'vendor_id': self.vendor_id,
            'category_id': self.category_id,
            'category_name': self.category.category_name if self.category else None,
            'phone': self.phone,
            'email': self.email,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'vendor_name': self.vendor.business_name if self.vendor else None
        }
    
    def __repr__(self):
        return f'<Employee {self.emp_name}>'