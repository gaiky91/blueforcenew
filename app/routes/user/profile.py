"""
User profile management routes and business logic
"""

from flask import render_template, flash, redirect, url_for
from flask_login import login_required, current_user
from app import db
from app.models.user import User
from app.forms.user_forms import ProfileUpdateForm
from app.utils.auth import user_required
from . import user_bp

@user_bp.route('/profile')
@login_required
@user_required
def profile():
    """User profile management page."""
    
    # Pre-populate form with current data
    form = ProfileUpdateForm(obj=current_user)
    
    # Get user's service request history summary
    from app.models.service_request import ServiceRequest
    
    total_requests = ServiceRequest.query.filter_by(user_id=current_user.id).count()
    completed_requests = ServiceRequest.query.filter_by(
        user_id=current_user.id, status='completed'
    ).count()
    
    # Calculate total spending
    total_spent = db.session.query(
        db.func.sum(ServiceRequest.total_amount)
    ).filter(
        ServiceRequest.user_id == current_user.id,
        ServiceRequest.status == 'completed'
    ).scalar() or 0
    
    # Get favorite categories (most requested)
    favorite_categories = db.session.query(
        ServiceRequest.category_id,
        db.func.count(ServiceRequest.request_id).label('count')
    ).filter(
        ServiceRequest.user_id == current_user.id
    ).group_by(
        ServiceRequest.category_id
    ).order_by(
        db.func.count(ServiceRequest.request_id).desc()
    ).limit(3).all()
    
    from app.models.category import Category
    favorite_category_names = []
    for cat_id, count in favorite_categories:
        if cat_id:
            category = Category.query.get(cat_id)
            if category:
                favorite_category_names.append(category.category_name)
    
    profile_stats = {
        'total_requests': total_requests,
        'completed_requests': completed_requests,
        'total_spent': float(total_spent),
        'favorite_categories': favorite_category_names
    }
    
    return render_template('user/profile.html',
                         form=form,
                         profile_stats=profile_stats)

@user_bp.route('/profile/update', methods=['POST'])
@login_required
@user_required
def update_profile():
    """Update user profile information."""
    
    form = ProfileUpdateForm()
    
    if form.validate_on_submit():
        try:
            # Check if username is already taken (by another user)
            existing_user = User.query.filter(
                User.username == form.username.data,
                User.id != current_user.id
            ).first()
            
            if existing_user:
                flash('Username is already taken.', 'error')
                return redirect(url_for('user.profile'))
            
            # Check if email is already taken (by another user)
            existing_email = User.query.filter(
                User.email == form.email.data,
                User.id != current_user.id
            ).first()
            
            if existing_email:
                flash('Email is already taken.', 'error')
                return redirect(url_for('user.profile'))
            
            # Update profile fields
            current_user.username = form.username.data
            current_user.email = form.email.data
            current_user.phone = form.phone.data
            
            db.session.commit()
            flash('Profile updated successfully!', 'success')
            
        except Exception as e:
            db.session.rollback()
            flash('Error updating profile. Please try again.', 'error')
    else:
        for field, errors in form.errors.items():
            for error in errors:
                flash(f'{field}: {error}', 'error')
    
    return redirect(url_for('user.profile'))

@user_bp.route('/profile/deactivate', methods=['POST'])
@login_required
@user_required
def deactivate_profile():
    """Deactivate user account (soft delete)."""
    
    try:
        current_user.is_active = False
        db.session.commit()
        
        flash('Your account has been deactivated. Contact support to reactivate.', 'warning')
        
        # Log out the user since account is deactivated
        from flask_login import logout_user
        logout_user()
        return redirect(url_for('main.index'))
        
    except Exception as e:
        db.session.rollback()
        flash('Error deactivating account. Please try again.', 'error')
    
    return redirect(url_for('user.profile'))