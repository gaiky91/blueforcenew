"""
Vendor models for vendor profiles and vendor-category relationships
"""

from datetime import datetime
from app import db

class VendorProfile(db.Model):
    """Vendor profile model extending user information."""
    
    __tablename__ = 'vendor_profiles'
    
    vendor_id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    business_name = db.Column(db.String(200))
    business_description = db.Column(db.Text)
    business_address = db.Column(db.Text)
    primary_category_id = db.Column(db.Integer, db.ForeignKey('categories.category_id'))
    rating = db.Column(db.Numeric(3, 2), default=0.00)
    total_reviews = db.Column(db.Integer, default=0)
    is_verified = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    primary_category = db.relationship('Category', foreign_keys=[primary_category_id], overlaps="vendor_profiles")
    vendor_categories = db.relationship('VendorCategory', backref='vendor_profile', 
                                      cascade='all, delete-orphan')
    employees = db.relationship('Employee', backref='vendor', 
                              cascade='all, delete-orphan')
    service_requests = db.relationship('ServiceRequest', backref='vendor', 
                                     cascade='all, delete-orphan')
    
    def __init__(self, user_id, business_name=None, business_description=None, 
                 business_address=None, primary_category_id=None):
        self.user_id = user_id
        self.business_name = business_name
        self.business_description = business_description
        self.business_address = business_address
        self.primary_category_id = primary_category_id
    
    def get_categories(self):
        """Get all categories this vendor serves."""
        return [vc.category for vc in self.vendor_categories]
    
    def add_category(self, category_id):
        """Add a category to this vendor."""
        if not any(vc.category_id == category_id for vc in self.vendor_categories):
            vendor_category = VendorCategory(
                vendor_id=self.vendor_id,
                category_id=category_id
            )
            db.session.add(vendor_category)
            return True
        return False
    
    def remove_category(self, category_id):
        """Remove a category from this vendor."""
        vendor_category = VendorCategory.query.filter_by(
            vendor_id=self.vendor_id,
            category_id=category_id
        ).first()
        if vendor_category:
            db.session.delete(vendor_category)
            return True
        return False
    
    def update_rating(self, new_rating):
        """Update vendor rating."""
        total_rating = self.rating * self.total_reviews + new_rating
        self.total_reviews += 1
        self.rating = total_rating / self.total_reviews
    
    def get_active_employees(self):
        """Get active employees for this vendor."""
        return [emp for emp in self.employees if emp.is_active]
    
    def get_pending_requests(self):
        """Get pending service requests."""
        return [req for req in self.service_requests if req.status == 'initiated']
    
    def get_completed_requests(self):
        """Get completed service requests."""
        return [req for req in self.service_requests if req.status == 'completed']
    
    def to_dict(self):
        """Convert vendor profile to dictionary."""
        return {
            'vendor_id': self.vendor_id,
            'user_id': self.user_id,
            'business_name': self.business_name,
            'business_description': self.business_description,
            'business_address': self.business_address,
            'primary_category_id': self.primary_category_id,
            'rating': float(self.rating) if self.rating else 0.0,
            'total_reviews': self.total_reviews,
            'is_verified': self.is_verified,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'categories': [cat.to_dict() for cat in self.get_categories()]
        }
    
    def __repr__(self):
        return f'<VendorProfile {self.business_name or self.user.username}>'

class VendorCategory(db.Model):
    """Many-to-many relationship between vendors and categories."""
    
    __tablename__ = 'vendor_categories'
    
    id = db.Column(db.Integer, primary_key=True)
    vendor_id = db.Column(db.Integer, db.ForeignKey('vendor_profiles.vendor_id'), 
                         nullable=False)
    category_id = db.Column(db.Integer, db.ForeignKey('categories.category_id'), 
                           nullable=False)
    
    # Relationships - category relationship handled by backref from Category.vendor_categories
    # vendor_profile relationship handled by backref from VendorProfile.vendor_categories
    
    # Ensure unique vendor-category combinations
    __table_args__ = (db.UniqueConstraint('vendor_id', 'category_id'),)
    
    def __init__(self, vendor_id, category_id):
        self.vendor_id = vendor_id
        self.category_id = category_id
    
    def to_dict(self):
        """Convert vendor category to dictionary."""
        return {
            'id': self.id,
            'vendor_id': self.vendor_id,
            'category_id': self.category_id,
            'vendor_name': self.vendor_profile.business_name if self.vendor_profile else None,
            'category_name': self.category.category_name if self.category else None
        }
    
    def __repr__(self):
        return f'<VendorCategory vendor_id={self.vendor_id} category_id={self.category_id}>'