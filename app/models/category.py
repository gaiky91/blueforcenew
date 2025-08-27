"""
Category model for service categories
"""

from datetime import datetime
from app import db

class Category(db.Model):
    """Category model for service categories."""
    
    __tablename__ = 'categories'
    
    category_id = db.Column(db.Integer, primary_key=True)
    category_name = db.Column(db.String(100), unique=True, nullable=False)
    description = db.Column(db.Text)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    vendor_categories = db.relationship('VendorCategory', backref='category', 
                                      cascade='all, delete-orphan')
    employees = db.relationship('Employee', backref='category')
    service_requests = db.relationship('ServiceRequest', backref='category')
    vendor_profiles = db.relationship('VendorProfile', overlaps="primary_category")
    
    def __init__(self, category_name, description=None):
        self.category_name = category_name
        self.description = description
    
    def get_vendor_count(self):
        """Get number of vendors in this category."""
        return len(self.vendor_categories)
    
    def get_active_vendors(self):
        """Get active vendors in this category."""
        return [vc.vendor_profile for vc in self.vendor_categories 
                if vc.vendor_profile.user.is_active]
    
    def to_dict(self):
        """Convert category object to dictionary."""
        return {
            'category_id': self.category_id,
            'category_name': self.category_name,
            'description': self.description,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'vendor_count': self.get_vendor_count()
        }
    
    def __repr__(self):
        return f'<Category {self.category_name}>'