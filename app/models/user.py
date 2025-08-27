"""
User model for authentication and user management
"""

from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from app import db

class User(UserMixin, db.Model):
    """User model for all user types (vendor, user, admin)."""
    
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False, index=True)
    email = db.Column(db.String(100), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    phone = db.Column(db.String(20))
    user_type = db.Column(db.String(20), nullable=False, 
                         default='user')  # 'vendor', 'user', 'admin'
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    vendor_profile = db.relationship('VendorProfile', backref='user', uselist=False, 
                                   cascade='all, delete-orphan')
    service_requests = db.relationship('ServiceRequest', backref='user', 
                                     cascade='all, delete-orphan')
    
    def __init__(self, username, email, password, user_type='user', phone=None):
        self.username = username
        self.email = email
        self.set_password(password)
        self.user_type = user_type
        self.phone = phone
    
    def set_password(self, password):
        """Hash and set password."""
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        """Check password against hash."""
        return check_password_hash(self.password_hash, password)
    
    def is_vendor(self):
        """Check if user is a vendor."""
        return self.user_type == 'vendor'
    
    def is_admin(self):
        """Check if user is an admin."""
        return self.user_type == 'admin'
    
    def is_regular_user(self):
        """Check if user is a regular user."""
        return self.user_type == 'user'
    
    def get_display_name(self):
        """Get display name for the user."""
        if self.is_vendor() and self.vendor_profile:
            return self.vendor_profile.business_name or self.username
        return self.username
    
    def to_dict(self):
        """Convert user object to dictionary."""
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'phone': self.phone,
            'user_type': self.user_type,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
    
    def __repr__(self):
        return f'<User {self.username}>'