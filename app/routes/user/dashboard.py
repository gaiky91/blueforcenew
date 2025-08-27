"""
User dashboard routes and business logic
"""

from flask import render_template, flash, redirect, url_for
from flask_login import login_required, current_user
from app import db
from app.models.service_request import ServiceRequest
from app.models.vendor import VendorProfile
from app.models.category import Category
from app.utils.auth import user_required
from datetime import datetime, timedelta
from . import user_bp

@user_bp.route('/dashboard')
@login_required
@user_required
def dashboard():
    """User dashboard with overview and recent activities."""
    
    # Get dashboard statistics
    active_requests = ServiceRequest.query.filter_by(
        user_id=current_user.id,
        status='in_progress'
    ).count()
    
    pending_requests = ServiceRequest.query.filter_by(
        user_id=current_user.id,
        status='initiated'
    ).count()
    
    completed_requests = ServiceRequest.query.filter_by(
        user_id=current_user.id,
        status='completed'
    ).count()
    
    # Recent service requests
    recent_requests = ServiceRequest.query.filter_by(
        user_id=current_user.id
    ).order_by(ServiceRequest.created_at.desc()).limit(5).all()
    
    # Popular categories (top 5 by request count)
    popular_categories = db.session.query(
        Category.category_id,
        Category.category_name,
        db.func.count(ServiceRequest.request_id).label('request_count')
    ).join(
        ServiceRequest, ServiceRequest.category_id == Category.category_id
    ).group_by(
        Category.category_id, Category.category_name
    ).order_by(
        db.func.count(ServiceRequest.request_id).desc()
    ).limit(5).all()
    
    # Recommended vendors (top rated vendors)
    from app.models.user import User
    recommended_vendors = VendorProfile.query.join(
        User, VendorProfile.user_id == User.id
    ).filter(
        User.is_active == True,
        VendorProfile.is_verified == True,
        VendorProfile.rating >= 4.0
    ).order_by(VendorProfile.rating.desc()).limit(4).all()
    
    stats = {
        'active_requests': active_requests,
        'pending_requests': pending_requests,
        'completed_requests': completed_requests,
        'total_requests': active_requests + pending_requests + completed_requests
    }
    
    return render_template('user/dashboard.html',
                         stats=stats,
                         recent_requests=recent_requests,
                         popular_categories=popular_categories,
                         recommended_vendors=recommended_vendors)

@user_bp.route('/overview')
@login_required
@user_required
def overview():
    """Detailed user overview and service history."""
    
    # Get service history for the last 6 months
    six_months_ago = datetime.now() - timedelta(days=180)
    
    # Monthly request counts
    monthly_stats = db.session.query(
        db.extract('month', ServiceRequest.created_at).label('month'),
        db.extract('year', ServiceRequest.created_at).label('year'),
        db.func.count(ServiceRequest.request_id).label('count'),
        db.func.sum(ServiceRequest.total_amount).label('total_spent')
    ).filter(
        ServiceRequest.user_id == current_user.id,
        ServiceRequest.created_at >= six_months_ago
    ).group_by(
        db.extract('year', ServiceRequest.created_at),
        db.extract('month', ServiceRequest.created_at)
    ).all()
    
    # Category-wise spending
    category_stats = db.session.query(
        Category.category_name,
        db.func.count(ServiceRequest.request_id).label('count'),
        db.func.sum(ServiceRequest.total_amount).label('total_spent'),
        db.func.avg(ServiceRequest.rating).label('avg_rating')
    ).join(
        ServiceRequest, ServiceRequest.category_id == Category.category_id
    ).filter(
        ServiceRequest.user_id == current_user.id,
        ServiceRequest.status == 'completed'
    ).group_by(Category.category_name).all()
    
    return render_template('user/overview.html',
                         monthly_stats=monthly_stats,
                         category_stats=category_stats)