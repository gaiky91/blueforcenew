"""
Vendor dashboard routes and business logic
"""

from flask import render_template, flash, redirect, url_for
from flask_login import login_required, current_user
from app import db
from app.models.service_request import ServiceRequest
from app.models.employee import Employee
from app.utils.auth import vendor_required
from datetime import datetime, timedelta
from . import vendor_bp

@vendor_bp.route('/dashboard')
@login_required
@vendor_required
def dashboard():
    """Vendor dashboard with overview and recent activities."""
    
    vendor_profile = current_user.vendor_profile
    
    # Get dashboard statistics
    pending_requests = ServiceRequest.query.filter_by(
        vendor_id=vendor_profile.vendor_id,
        status='initiated'
    ).count()
    
    active_requests = ServiceRequest.query.filter_by(
        vendor_id=vendor_profile.vendor_id,
        status='in_progress'
    ).count()
    
    completed_requests = ServiceRequest.query.filter_by(
        vendor_id=vendor_profile.vendor_id,
        status='completed'
    ).count()
    
    total_employees = Employee.query.filter_by(
        vendor_id=vendor_profile.vendor_id,
        is_active=True
    ).count()
    
    # Recent service requests
    recent_requests = ServiceRequest.query.filter_by(
        vendor_id=vendor_profile.vendor_id
    ).order_by(ServiceRequest.created_at.desc()).limit(5).all()
    
    # Monthly earnings (if implemented)
    current_month = datetime.now().month
    current_year = datetime.now().year
    monthly_earnings = db.session.query(
        db.func.sum(ServiceRequest.total_amount)
    ).filter(
        ServiceRequest.vendor_id == vendor_profile.vendor_id,
        ServiceRequest.status == 'completed',
        db.extract('month', ServiceRequest.updated_at) == current_month,
        db.extract('year', ServiceRequest.updated_at) == current_year
    ).scalar() or 0
    
    stats = {
        'pending_requests': pending_requests,
        'active_requests': active_requests,
        'completed_requests': completed_requests,
        'total_employees': total_employees,
        'monthly_earnings': float(monthly_earnings),
        'rating': float(vendor_profile.rating) if vendor_profile.rating else 0.0,
        'total_reviews': vendor_profile.total_reviews
    }
    
    return render_template('vendor/dashboard.html',
                         vendor_profile=vendor_profile,
                         stats=stats,
                         recent_requests=recent_requests)

@vendor_bp.route('/overview')
@login_required
@vendor_required
def overview():
    """Detailed vendor overview and analytics."""
    
    vendor_profile = current_user.vendor_profile
    
    # Get performance metrics for the last 6 months
    six_months_ago = datetime.now() - timedelta(days=180)
    
    # Monthly request counts
    monthly_stats = db.session.query(
        db.extract('month', ServiceRequest.created_at).label('month'),
        db.extract('year', ServiceRequest.created_at).label('year'),
        db.func.count(ServiceRequest.request_id).label('count'),
        db.func.sum(ServiceRequest.total_amount).label('earnings')
    ).filter(
        ServiceRequest.vendor_id == vendor_profile.vendor_id,
        ServiceRequest.created_at >= six_months_ago
    ).group_by(
        db.extract('year', ServiceRequest.created_at),
        db.extract('month', ServiceRequest.created_at)
    ).all()
    
    # Category-wise performance
    category_stats = db.session.query(
        ServiceRequest.category_id,
        db.func.count(ServiceRequest.request_id).label('count'),
        db.func.avg(ServiceRequest.rating).label('avg_rating')
    ).filter(
        ServiceRequest.vendor_id == vendor_profile.vendor_id,
        ServiceRequest.status == 'completed'
    ).group_by(ServiceRequest.category_id).all()
    
    return render_template('vendor/overview.html',
                         vendor_profile=vendor_profile,
                         monthly_stats=monthly_stats,
                         category_stats=category_stats)