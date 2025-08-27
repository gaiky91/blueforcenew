"""
Service Request model for managing service bookings and requests
"""

from datetime import datetime
from app import db

class ServiceRequest(db.Model):
    """Service request model for booking and managing services."""
    
    __tablename__ = 'service_requests'
    
    request_id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    vendor_id = db.Column(db.Integer, db.ForeignKey('vendor_profiles.vendor_id'), 
                         nullable=False)
    category_id = db.Column(db.Integer, db.ForeignKey('categories.category_id'))
    service_description = db.Column(db.Text, nullable=False)
    requested_date = db.Column(db.Date)
    requested_time = db.Column(db.Time)
    status = db.Column(db.String(20), default='initiated')  # initiated, accepted, in_progress, completed, cancelled
    rating = db.Column(db.Integer)  # 1-5 stars
    review_text = db.Column(db.Text)
    total_amount = db.Column(db.Numeric(10, 2))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Status constraints
    __table_args__ = (
        db.CheckConstraint(status.in_(['initiated', 'accepted', 'in_progress', 'completed', 'cancelled'])),
        db.CheckConstraint('rating >= 1 AND rating <= 5'),
    )
    
    def __init__(self, user_id, vendor_id, service_description, category_id=None, 
                 requested_date=None, requested_time=None):
        self.user_id = user_id
        self.vendor_id = vendor_id
        self.service_description = service_description
        self.category_id = category_id
        self.requested_date = requested_date
        self.requested_time = requested_time
    
    def accept_request(self):
        """Accept the service request."""
        if self.status == 'initiated':
            self.status = 'accepted'
            return True
        return False
    
    def start_service(self):
        """Start the service (mark as in progress)."""
        if self.status == 'accepted':
            self.status = 'in_progress'
            return True
        return False
    
    def complete_service(self, total_amount=None):
        """Complete the service."""
        if self.status == 'in_progress':
            self.status = 'completed'
            if total_amount:
                self.total_amount = total_amount
            return True
        return False
    
    def cancel_request(self):
        """Cancel the service request."""
        if self.status in ['initiated', 'accepted']:
            self.status = 'cancelled'
            return True
        return False
    
    def add_review(self, rating, review_text=None):
        """Add rating and review to completed service."""
        if self.status == 'completed' and 1 <= rating <= 5:
            self.rating = rating
            self.review_text = review_text
            
            # Update vendor rating
            if self.vendor:
                self.vendor.update_rating(rating)
            
            return True
        return False
    
    def is_editable(self):
        """Check if request can be edited."""
        return self.status == 'initiated'
    
    def is_cancellable(self):
        """Check if request can be cancelled."""
        return self.status in ['initiated', 'accepted']
    
    def can_be_rated(self):
        """Check if service can be rated."""
        return self.status == 'completed' and self.rating is None
    
    def get_status_display(self):
        """Get human-readable status."""
        status_map = {
            'initiated': 'Pending',
            'accepted': 'Accepted',
            'in_progress': 'In Progress',
            'completed': 'Completed',
            'cancelled': 'Cancelled'
        }
        return status_map.get(self.status, self.status.title())
    
    def to_dict(self):
        """Convert service request to dictionary."""
        return {
            'request_id': self.request_id,
            'user_id': self.user_id,
            'vendor_id': self.vendor_id,
            'category_id': self.category_id,
            'service_description': self.service_description,
            'requested_date': self.requested_date.isoformat() if self.requested_date else None,
            'requested_time': self.requested_time.strftime('%H:%M') if self.requested_time else None,
            'status': self.status,
            'status_display': self.get_status_display(),
            'rating': self.rating,
            'review_text': self.review_text,
            'total_amount': float(self.total_amount) if self.total_amount else None,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'user_name': self.user.username if self.user else None,
            'vendor_name': self.vendor.business_name if self.vendor else None,
            'category_name': self.category.category_name if self.category else None,
            'is_editable': self.is_editable(),
            'is_cancellable': self.is_cancellable(),
            'can_be_rated': self.can_be_rated()
        }
    
    def __repr__(self):
        return f'<ServiceRequest {self.request_id}: {self.status}>'