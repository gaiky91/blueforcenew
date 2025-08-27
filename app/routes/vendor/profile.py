"""
Vendor profile management routes and business logic
"""

from flask import render_template, flash, redirect, url_for, request
from flask_login import login_required, current_user
from app import db
from app.models.vendor import VendorProfile
from app.models.category import Category
from app.forms.vendor_forms import VendorProfileForm
from app.utils.auth import vendor_required
from . import vendor_bp

@vendor_bp.route('/profile')
@login_required
@vendor_required
def profile():
    """Vendor profile management dashboard."""
    
    vendor_profile = current_user.vendor_profile
    
    # Pre-populate form with current data
    form = VendorProfileForm(obj=vendor_profile)
    
    # Get available categories for primary category selection
    available_categories = Category.query.filter_by(is_active=True).all()
    form.primary_category_id.choices = [
        (cat.category_id, cat.category_name) 
        for cat in available_categories
    ]
    
    # If vendor has a primary category set, make sure it's selected
    if vendor_profile.primary_category_id:
        form.primary_category_id.data = vendor_profile.primary_category_id
    
    return render_template('vendor/profile.html',
                         vendor_profile=vendor_profile,
                         form=form)

@vendor_bp.route('/profile/update', methods=['POST'])
@login_required
@vendor_required
def update_profile():
    """Update vendor profile information."""
    
    vendor_profile = current_user.vendor_profile
    form = VendorProfileForm()
    
    # Get available categories for primary category selection
    available_categories = Category.query.filter_by(is_active=True).all()
    form.primary_category_id.choices = [
        (cat.category_id, cat.category_name) 
        for cat in available_categories
    ]
    
    if form.validate_on_submit():
        try:
            # Update profile fields
            vendor_profile.business_name = form.business_name.data
            vendor_profile.business_description = form.business_description.data
            vendor_profile.business_address = form.business_address.data
            vendor_profile.primary_category_id = form.primary_category_id.data
            
            db.session.commit()
            flash('Profile updated successfully!', 'success')
            
        except Exception as e:
            db.session.rollback()
            flash('Error updating profile. Please try again.', 'error')
    else:
        for field, errors in form.errors.items():
            for error in errors:
                flash(f'{field}: {error}', 'error')
    
    return redirect(url_for('vendor.profile'))

@vendor_bp.route('/profile/toggle-availability', methods=['POST'])
@login_required
@vendor_required
def toggle_availability():
    """Toggle vendor availability status."""
    
    vendor_profile = current_user.vendor_profile
    
    try:
        vendor_profile.is_available = not vendor_profile.is_available
        db.session.commit()
        
        status = 'available' if vendor_profile.is_available else 'unavailable'
        flash(f'Your availability status has been set to {status}.', 'success')
        
    except Exception as e:
        db.session.rollback()
        flash('Error updating availability status. Please try again.', 'error')
    
    return redirect(url_for('vendor.profile'))

@vendor_bp.route('/profile/deactivate', methods=['POST'])
@login_required
@vendor_required
def deactivate_profile():
    """Deactivate vendor profile (soft delete)."""
    
    vendor_profile = current_user.vendor_profile
    
    try:
        vendor_profile.is_active = False
        vendor_profile.is_available = False
        current_user.is_active = False
        
        db.session.commit()
        flash('Your vendor profile has been deactivated. Contact support to reactivate.', 'warning')
        
        # Log out the user since account is deactivated
        from flask_login import logout_user
        logout_user()
        return redirect(url_for('main.index'))
        
    except Exception as e:
        db.session.rollback()
        flash('Error deactivating profile. Please try again.', 'error')
    
    return redirect(url_for('vendor.profile'))