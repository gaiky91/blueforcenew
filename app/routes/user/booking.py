"""
User booking system routes and business logic
"""

from flask import render_template, flash, redirect, url_for, request
from flask_login import login_required, current_user
from app import db
from app.models.service_request import ServiceRequest
from app.models.vendor import VendorProfile
from app.models.category import Category
from app.forms.user_forms import ServiceRequestForm, ReviewForm, BookingUpdateForm
from app.utils.auth import user_required
from datetime import datetime
from . import user_bp

@user_bp.route('/book/<int:vendor_id>')
@login_required
@user_required
def book_service(vendor_id):
    """Initiate service booking with a vendor."""
    
    from app.models.user import User
    vendor = VendorProfile.query.join(
        User, VendorProfile.user_id == User.id
    ).filter(
        VendorProfile.vendor_id == vendor_id,
        User.is_active == True,
        VendorProfile.is_verified == True
    ).first_or_404()
    
    # Get vendor's service categories
    vendor_categories = vendor.get_categories()
    
    # Create form with vendor-specific categories
    form = ServiceRequestForm(vendor_categories=vendor_categories)
    form.vendor_id.data = vendor_id
    
    return render_template('user/book_service.html',
                         vendor=vendor,
                         vendor_categories=vendor_categories,
                         form=form)

@user_bp.route('/book/<int:vendor_id>/submit', methods=['POST'])
@login_required
@user_required
def submit_booking(vendor_id):
    """Submit a service booking request."""
    
    vendor = VendorProfile.query.join(
        User, VendorProfile.user_id == User.id
    ).filter(
        VendorProfile.vendor_id == vendor_id,
        User.is_active == True,
        VendorProfile.is_verified == True
    ).first_or_404()
    
    vendor_categories = vendor.get_categories()
    form = ServiceRequestForm(vendor_categories=vendor_categories)
    
    if form.validate_on_submit():
        try:
            # Create service request
            service_request = ServiceRequest(
                user_id=current_user.id,
                vendor_id=vendor_id,
                category_id=form.category_id.data if form.category_id.data > 0 else None,
                service_description=form.service_description.data,
                requested_date=form.requested_date.data,
                requested_time=form.requested_time.data,
                status='initiated'
            )
            
            db.session.add(service_request)
            db.session.commit()
            
            flash(f'Service request submitted successfully to {vendor.business_name}!', 'success')
            return redirect(url_for('user.booking_detail', request_id=service_request.request_id))
            
        except Exception as e:
            db.session.rollback()
            flash('Error submitting service request. Please try again.', 'error')
    else:
        for field, errors in form.errors.items():
            for error in errors:
                flash(f'{field}: {error}', 'error')
    
    return render_template('user/book_service.html',
                         vendor=vendor,
                         vendor_categories=vendor_categories,
                         form=form)

@user_bp.route('/bookings')
@login_required
@user_required
def bookings():
    """View all user's service bookings with filtering."""
    
    # Get filter parameters
    status_filter = request.args.get('status', '')
    category_filter = request.args.get('category', '')
    page = request.args.get('page', 1, type=int)
    per_page = 10
    
    # Build query
    query = ServiceRequest.query.filter_by(user_id=current_user.id)
    
    # Apply filters
    if status_filter:
        query = query.filter(ServiceRequest.status == status_filter)
    
    if category_filter:
        query = query.filter(ServiceRequest.category_id == int(category_filter))
    
    # Order by creation date (newest first)
    query = query.order_by(ServiceRequest.created_at.desc())
    
    # Paginate results
    bookings = query.paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    # Get categories for filter dropdown
    categories = Category.query.filter_by(is_active=True).all()
    
    # Get booking statistics
    stats = {
        'total': ServiceRequest.query.filter_by(user_id=current_user.id).count(),
        'pending': ServiceRequest.query.filter_by(
            user_id=current_user.id, status='initiated'
        ).count(),
        'active': ServiceRequest.query.filter_by(
            user_id=current_user.id, status='in_progress'
        ).count(),
        'completed': ServiceRequest.query.filter_by(
            user_id=current_user.id, status='completed'
        ).count()
    }
    
    return render_template('user/bookings.html',
                         bookings=bookings,
                         categories=categories,
                         stats=stats,
                         current_filters={
                             'status': status_filter,
                             'category': category_filter
                         })

@user_bp.route('/booking/<int:request_id>')
@login_required
@user_required
def booking_detail(request_id):
    """View detailed booking information."""
    
    booking = ServiceRequest.query.filter_by(
        request_id=request_id,
        user_id=current_user.id
    ).first_or_404()
    
    # Create forms for updating and reviewing
    update_form = BookingUpdateForm(obj=booking)
    review_form = ReviewForm()
    
    return render_template('user/booking_detail.html',
                         booking=booking,
                         update_form=update_form,
                         review_form=review_form)

@user_bp.route('/booking/<int:request_id>/update', methods=['POST'])
@login_required
@user_required
def update_booking(request_id):
    """Update booking details (only if not yet accepted)."""
    
    booking = ServiceRequest.query.filter_by(
        request_id=request_id,
        user_id=current_user.id
    ).first_or_404()
    
    # Only allow updates if booking is still in initiated status
    if booking.status != 'initiated':
        flash('This booking can no longer be modified.', 'error')
        return redirect(url_for('user.booking_detail', request_id=request_id))
    
    form = BookingUpdateForm()
    
    if form.validate_on_submit():
        try:
            booking.service_description = form.service_description.data
            booking.requested_date = form.requested_date.data
            booking.requested_time = form.requested_time.data
            booking.updated_at = datetime.utcnow()
            
            db.session.commit()
            flash('Booking updated successfully!', 'success')
            
        except Exception as e:
            db.session.rollback()
            flash('Error updating booking. Please try again.', 'error')
    else:
        for field, errors in form.errors.items():
            for error in errors:
                flash(f'{field}: {error}', 'error')
    
    return redirect(url_for('user.booking_detail', request_id=request_id))

@user_bp.route('/booking/<int:request_id>/cancel', methods=['POST'])
@login_required
@user_required
def cancel_booking(request_id):
    """Cancel a booking request."""
    
    booking = ServiceRequest.query.filter_by(
        request_id=request_id,
        user_id=current_user.id
    ).first_or_404()
    
    # Only allow cancellation if not completed
    if booking.status == 'completed':
        flash('Completed bookings cannot be cancelled.', 'error')
        return redirect(url_for('user.booking_detail', request_id=request_id))
    
    try:
        booking.status = 'cancelled'
        booking.updated_at = datetime.utcnow()
        
        db.session.commit()
        flash('Booking cancelled successfully.', 'info')
        
    except Exception as e:
        db.session.rollback()
        flash('Error cancelling booking. Please try again.', 'error')
    
    return redirect(url_for('user.bookings'))

@user_bp.route('/booking/<int:request_id>/review', methods=['POST'])
@login_required
@user_required
def submit_review(request_id):
    """Submit a review for a completed service."""
    
    booking = ServiceRequest.query.filter_by(
        request_id=request_id,
        user_id=current_user.id,
        status='completed'
    ).first_or_404()
    
    # Check if already reviewed
    if booking.rating is not None:
        flash('You have already reviewed this service.', 'warning')
        return redirect(url_for('user.booking_detail', request_id=request_id))
    
    form = ReviewForm()
    
    if form.validate_on_submit():
        try:
            # Update booking with review
            booking.rating = form.rating.data
            booking.review_text = form.review_text.data
            booking.updated_at = datetime.utcnow()
            
            # Update vendor's overall rating
            vendor = booking.vendor
            completed_requests = ServiceRequest.query.filter_by(
                vendor_id=vendor.vendor_id,
                status='completed'
            ).filter(ServiceRequest.rating.isnot(None)).all()
            
            if completed_requests:
                total_rating = sum(req.rating for req in completed_requests)
                vendor.rating = total_rating / len(completed_requests)
                vendor.total_reviews = len(completed_requests)
            
            db.session.commit()
            flash('Review submitted successfully!', 'success')
            
        except Exception as e:
            db.session.rollback()
            flash('Error submitting review. Please try again.', 'error')
    else:
        for field, errors in form.errors.items():
            for error in errors:
                flash(f'{field}: {error}', 'error')
    
    return redirect(url_for('user.booking_detail', request_id=request_id))