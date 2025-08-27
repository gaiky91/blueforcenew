"""
Admin dashboard routes and business logic
"""

from flask import render_template, flash, redirect, url_for
from flask_login import login_required, current_user
from app import db
from app.models.user import User
from app.models.vendor import VendorProfile
from app.models.service_request import ServiceRequest
from app.models.category import Category
from app.utils.auth import admin_required
from . import admin_bp

@admin_bp.route('/dashboard')
@login_required
@admin_required
def dashboard():
    """Admin dashboard with overview statistics."""
    
    # Get statistics
    total_users = User.query.filter_by(user_type='user').count()
    total_vendors = User.query.filter_by(user_type='vendor').count()
    total_categories = Category.query.filter_by(is_active=True).count()
    
    # Service request statistics
    pending_requests = ServiceRequest.query.filter_by(status='initiated').count()
    active_requests = ServiceRequest.query.filter_by(status='in_progress').count()
    completed_requests = ServiceRequest.query.filter_by(status='completed').count()
    
    # Recent activities
    recent_users = User.query.filter_by(user_type='user').order_by(
        User.created_at.desc()
    ).limit(5).all()
    
    recent_vendors = VendorProfile.query.join(User).order_by(
        VendorProfile.created_at.desc()
    ).limit(5).all()
    
    recent_requests = ServiceRequest.query.order_by(
        ServiceRequest.created_at.desc()
    ).limit(10).all()
    
    # Unverified vendors
    unverified_vendors = VendorProfile.query.filter_by(is_verified=False).count()
    
    stats = {
        'total_users': total_users,
        'total_vendors': total_vendors,
        'total_categories': total_categories,
        'pending_requests': pending_requests,
        'active_requests': active_requests,
        'completed_requests': completed_requests,
        'unverified_vendors': unverified_vendors
    }
    
    return render_template('admin/dashboard.html',
                         stats=stats,
                         recent_users=recent_users,
                         recent_vendors=recent_vendors,
                         recent_requests=recent_requests)

@admin_bp.route('/analytics')
@login_required
@admin_required
def analytics():
    """Advanced analytics and reporting."""
    
    # Category popularity
    category_stats = db.session.query(
        Category.category_name,
        db.func.count(ServiceRequest.request_id).label('request_count')
    ).join(ServiceRequest).group_by(Category.category_id).all()
    
    # Vendor performance
    top_vendors = db.session.query(
        VendorProfile.business_name,
        VendorProfile.rating,
        VendorProfile.total_reviews,
        db.func.count(ServiceRequest.request_id).label('total_requests')
    ).join(ServiceRequest).group_by(VendorProfile.vendor_id).order_by(
        VendorProfile.rating.desc()
    ).limit(10).all()
    
    return render_template('admin/analytics.html',
                         category_stats=category_stats,
                         top_vendors=top_vendors)