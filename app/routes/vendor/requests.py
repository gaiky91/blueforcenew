"""
Vendor service request management routes and business logic
"""

from flask import render_template, flash, redirect, url_for, request, jsonify
from flask_login import login_required, current_user
from app import db
from app.models.service_request import ServiceRequest
from app.models.user import User
from app.models.category import Category
from app.forms.vendor_forms import ServiceRequestUpdateForm
from app.utils.auth import vendor_required
from datetime import datetime, timedelta
from sqlalchemy import and_, or_
from . import vendor_bp

@vendor_bp.route('/requests')
@login_required
@vendor_required
def requests():
    """Vendor service requests list with filtering and pagination."""
    
    vendor_profile = current_user.vendor_profile
    
    # Get filter parameters
    status_filter = request.args.get('status', '')
    category_filter = request.args.get('category', '')
    date_filter = request.args.get('date_range', '')
    search_query = request.args.get('search', '')
    page = request.args.get('page', 1, type=int)
    per_page = 10
    
    # Build query
    query = ServiceRequest.query.filter_by(vendor_id=vendor_profile.vendor_id)
    
    # Apply filters
    if status_filter:
        query = query.filter(ServiceRequest.status == status_filter)
    
    if category_filter:
        query = query.filter(ServiceRequest.category_id == int(category_filter))
    
    if date_filter:
        if date_filter == 'today':
            today = datetime.now().date()
            query = query.filter(ServiceRequest.created_at >= today)
        elif date_filter == 'week':
            week_ago = datetime.now() - timedelta(days=7)
            query = query.filter(ServiceRequest.created_at >= week_ago)
        elif date_filter == 'month':
            month_ago = datetime.now() - timedelta(days=30)
            query = query.filter(ServiceRequest.created_at >= month_ago)
    
    if search_query:
        query = query.join(User, ServiceRequest.user_id == User.user_id).filter(
            or_(
                ServiceRequest.service_description.contains(search_query),
                User.username.contains(search_query),
                User.email.contains(search_query)
            )
        )
    
    # Order by creation date (newest first)
    query = query.order_by(ServiceRequest.created_at.desc())
    
    # Paginate results
    service_requests = query.paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    # Get categories for filter dropdown
    vendor_categories = vendor_profile.get_categories()
    
    # Get request statistics
    stats = {
        'total': ServiceRequest.query.filter_by(vendor_id=vendor_profile.vendor_id).count(),
        'pending': ServiceRequest.query.filter_by(
            vendor_id=vendor_profile.vendor_id, status='initiated'
        ).count(),
        'active': ServiceRequest.query.filter_by(
            vendor_id=vendor_profile.vendor_id, status='in_progress'
        ).count(),
        'completed': ServiceRequest.query.filter_by(
            vendor_id=vendor_profile.vendor_id, status='completed'
        ).count()
    }
    
    return render_template('vendor/requests.html',
                         service_requests=service_requests,
                         vendor_categories=vendor_categories,
                         stats=stats,
                         current_filters={
                             'status': status_filter,
                             'category': category_filter,
                             'date_range': date_filter,
                             'search': search_query
                         })

@vendor_bp.route('/requests/<int:request_id>')
@login_required
@vendor_required
def request_detail(request_id):
    """View detailed service request."""
    
    vendor_profile = current_user.vendor_profile
    service_request = ServiceRequest.query.filter_by(
        request_id=request_id,
        vendor_id=vendor_profile.vendor_id
    ).first_or_404()
    
    form = ServiceRequestUpdateForm(obj=service_request)
    
    return render_template('vendor/request_detail.html',
                         service_request=service_request,
                         form=form)

@vendor_bp.route('/requests/<int:request_id>/update', methods=['POST'])
@login_required
@vendor_required
def update_request(request_id):
    """Update service request status and details."""
    
    vendor_profile = current_user.vendor_profile
    service_request = ServiceRequest.query.filter_by(
        request_id=request_id,
        vendor_id=vendor_profile.vendor_id
    ).first_or_404()
    
    form = ServiceRequestUpdateForm()
    
    if form.validate_on_submit():
        old_status = service_request.status
        
        # Update request details
        service_request.status = form.status.data
        if form.total_amount.data:
            service_request.total_amount = form.total_amount.data
        if form.notes.data:
            service_request.vendor_notes = form.notes.data
        
        service_request.updated_at = datetime.utcnow()
        
        try:
            db.session.commit()
            
            # Flash appropriate message based on status change
            status_messages = {
                'accepted': 'Service request accepted successfully!',
                'in_progress': 'Service request marked as in progress.',
                'completed': 'Service request marked as completed.',
                'cancelled': 'Service request cancelled.'
            }
            
            if form.status.data != old_status:
                flash(status_messages.get(form.status.data, 'Service request updated successfully!'), 'success')
            else:
                flash('Service request updated successfully!', 'success')
                
        except Exception as e:
            db.session.rollback()
            flash('Error updating service request. Please try again.', 'error')
    
    else:
        for field, errors in form.errors.items():
            for error in errors:
                flash(f'{field}: {error}', 'error')
    
    return redirect(url_for('vendor.request_detail', request_id=request_id))

@vendor_bp.route('/requests/<int:request_id>/accept', methods=['POST'])
@login_required
@vendor_required
def accept_request(request_id):
    """Quick accept a service request."""
    
    vendor_profile = current_user.vendor_profile
    service_request = ServiceRequest.query.filter_by(
        request_id=request_id,
        vendor_id=vendor_profile.vendor_id,
        status='initiated'
    ).first_or_404()
    
    service_request.status = 'accepted'
    service_request.updated_at = datetime.utcnow()
    
    try:
        db.session.commit()
        flash('Service request accepted successfully!', 'success')
    except Exception as e:
        db.session.rollback()
        flash('Error accepting service request. Please try again.', 'error')
    
    return redirect(url_for('vendor.requests'))

@vendor_bp.route('/requests/<int:request_id>/reject', methods=['POST'])
@login_required
@vendor_required
def reject_request(request_id):
    """Quick reject a service request."""
    
    vendor_profile = current_user.vendor_profile
    service_request = ServiceRequest.query.filter_by(
        request_id=request_id,
        vendor_id=vendor_profile.vendor_id,
        status='initiated'
    ).first_or_404()
    
    service_request.status = 'cancelled'
    service_request.vendor_notes = 'Request declined by vendor'
    service_request.updated_at = datetime.utcnow()
    
    try:
        db.session.commit()
        flash('Service request declined.', 'info')
    except Exception as e:
        db.session.rollback()
        flash('Error declining service request. Please try again.', 'error')
    
    return redirect(url_for('vendor.requests'))

@vendor_bp.route('/api/requests/stats')
@login_required
@vendor_required
def api_request_stats():
    """API endpoint for request statistics."""
    
    vendor_profile = current_user.vendor_profile
    
    # Monthly request counts for the last 6 months
    six_months_ago = datetime.now() - timedelta(days=180)
    
    monthly_stats = db.session.query(
        db.extract('month', ServiceRequest.created_at).label('month'),
        db.extract('year', ServiceRequest.created_at).label('year'),
        db.func.count(ServiceRequest.request_id).label('count')
    ).filter(
        ServiceRequest.vendor_id == vendor_profile.vendor_id,
        ServiceRequest.created_at >= six_months_ago
    ).group_by(
        db.extract('year', ServiceRequest.created_at),
        db.extract('month', ServiceRequest.created_at)
    ).all()
    
    # Status distribution
    status_stats = db.session.query(
        ServiceRequest.status,
        db.func.count(ServiceRequest.request_id).label('count')
    ).filter(
        ServiceRequest.vendor_id == vendor_profile.vendor_id
    ).group_by(ServiceRequest.status).all()
    
    return jsonify({
        'monthly_stats': [
            {
                'month': int(stat.month),
                'year': int(stat.year),
                'count': stat.count
            }
            for stat in monthly_stats
        ],
        'status_stats': [
            {
                'status': stat.status,
                'count': stat.count
            }
            for stat in status_stats
        ]
    })