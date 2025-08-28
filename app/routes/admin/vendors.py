"""
Admin vendor management routes and business logic
"""

from flask import render_template, flash, redirect, url_for, request, jsonify
from flask_login import login_required, current_user
from app import db
from app.models.user import User
from app.models.vendor import VendorProfile, VendorCategory
from app.models.service_request import ServiceRequest
from app.models.category import Category
from app.utils.auth import admin_required
from . import admin_bp

@admin_bp.route('/vendors')
@login_required
@admin_required
def vendors():
    """List all vendors with pagination and filtering."""
    
    page = request.args.get('page', 1, type=int)
    search = request.args.get('search', '')
    status = request.args.get('status', '')
    category_id = request.args.get('category', type=int)
    
    query = VendorProfile.query.join(User)
    
    # Apply filters
    if search:
        query = query.filter(
            (VendorProfile.business_name.contains(search)) |
            (User.username.contains(search)) |
            (User.email.contains(search))
        )
    
    if status == 'verified':
        query = query.filter_by(is_verified=True)
    elif status == 'unverified':
        query = query.filter_by(is_verified=False)
    elif status == 'active':
        query = query.filter(User.is_active == True)
    elif status == 'inactive':
        query = query.filter(User.is_active == False)
    
    if category_id:
        query = query.join(VendorCategory).filter(
            VendorCategory.category_id == category_id
        )
    
    # Paginate results
    vendors = query.order_by(VendorProfile.created_at.desc()).paginate(
        page=page, per_page=20, error_out=False
    )
    
    # Get categories for filter dropdown
    categories = Category.query.filter_by(is_active=True).all()
    
    return render_template('admin/vendors.html', 
                         vendors=vendors,
                         categories=categories,
                         search=search, 
                         status=status,
                         selected_category=category_id)

@admin_bp.route('/vendors/<int:vendor_id>')
@login_required
@admin_required
def vendor_detail(vendor_id):
    """View detailed vendor information."""
    
    vendor = VendorProfile.query.get_or_404(vendor_id)
    
    # Get vendor's service requests
    service_requests = ServiceRequest.query.filter_by(vendor_id=vendor_id).order_by(
        ServiceRequest.created_at.desc()
    ).limit(10).all()
    
    # Get vendor's categories
    vendor_categories = vendor.get_categories()
    
    # Get statistics
    total_requests = ServiceRequest.query.filter_by(vendor_id=vendor_id).count()
    completed_requests = ServiceRequest.query.filter_by(
        vendor_id=vendor_id, status='completed'
    ).count()
    cancelled_requests = ServiceRequest.query.filter_by(
        vendor_id=vendor_id, status='cancelled'
    ).count()
    pending_requests = ServiceRequest.query.filter_by(
        vendor_id=vendor_id, status='initiated'
    ).count()
    
    # Calculate completion rate
    completion_rate = (completed_requests / total_requests * 100) if total_requests > 0 else 0
    
    stats = {
        'total_requests': total_requests,
        'completed_requests': completed_requests,
        'cancelled_requests': cancelled_requests,
        'pending_requests': pending_requests,
        'completion_rate': round(completion_rate, 1)
    }
    
    return render_template('admin/vendor_detail.html', 
                         vendor=vendor,
                         service_requests=service_requests, 
                         vendor_categories=vendor_categories,
                         stats=stats)

@admin_bp.route('/vendors/<int:vendor_id>/verify', methods=['POST'])
@login_required
@admin_required
def verify_vendor(vendor_id):
    """Toggle vendor verification status."""
    
    vendor = VendorProfile.query.get_or_404(vendor_id)
    
    try:
        vendor.is_verified = not vendor.is_verified
        db.session.commit()
        
        status = 'verified' if vendor.is_verified else 'unverified'
        flash(f'Vendor {vendor.business_name} has been {status}.', 'success')
        
    except Exception as e:
        db.session.rollback()
        flash('Failed to update vendor verification status.', 'error')
    
    return redirect(url_for('admin.vendor_detail', vendor_id=vendor_id))

@admin_bp.route('/vendors/<int:vendor_id>/toggle-status', methods=['POST'])
@login_required
@admin_required
def toggle_vendor_status(vendor_id):
    """Toggle vendor user account status."""
    
    vendor = VendorProfile.query.get_or_404(vendor_id)
    user = vendor.user
    
    try:
        user.is_active = not user.is_active
        db.session.commit()
        
        status = 'activated' if user.is_active else 'deactivated'
        flash(f'Vendor account for {vendor.business_name} has been {status}.', 'success')
        
    except Exception as e:
        db.session.rollback()
        flash('Failed to update vendor account status.', 'error')
    
    return redirect(url_for('admin.vendor_detail', vendor_id=vendor_id))

@admin_bp.route('/vendors/<int:vendor_id>/delete', methods=['POST'])
@login_required
@admin_required
def delete_vendor(vendor_id):
    """Delete a vendor profile and associated user account."""
    
    vendor = VendorProfile.query.get_or_404(vendor_id)
    user = vendor.user
    
    # Check for active service requests
    active_requests = ServiceRequest.query.filter_by(
        vendor_id=vendor_id,
        status__in=['initiated', 'accepted', 'in_progress']
    ).count()
    
    if active_requests > 0:
        flash('Cannot delete vendor with active service requests.', 'error')
        return redirect(url_for('admin.vendor_detail', vendor_id=vendor_id))
    
    try:
        # Delete vendor profile (cascade will handle related records)
        vendor_name = vendor.business_name
        db.session.delete(vendor)
        db.session.delete(user)
        db.session.commit()
        
        flash(f'Vendor {vendor_name} has been deleted.', 'success')
        return redirect(url_for('admin.vendors'))
        
    except Exception as e:
        db.session.rollback()
        flash('Failed to delete vendor.', 'error')
        return redirect(url_for('admin.vendor_detail', vendor_id=vendor_id))

@admin_bp.route('/vendors/bulk-verify', methods=['POST'])
@login_required
@admin_required
def bulk_verify_vendors():
    """Bulk verify multiple vendors."""
    
    vendor_ids = request.form.getlist('vendor_ids')
    action = request.form.get('action')
    
    if not vendor_ids:
        flash('No vendors selected.', 'error')
        return redirect(url_for('admin.vendors'))
    
    try:
        vendors = VendorProfile.query.filter(VendorProfile.vendor_id.in_(vendor_ids)).all()
        
        if action == 'verify':
            for vendor in vendors:
                vendor.is_verified = True
            flash(f'{len(vendors)} vendors have been verified.', 'success')
        elif action == 'unverify':
            for vendor in vendors:
                vendor.is_verified = False
            flash(f'{len(vendors)} vendors have been unverified.', 'success')
        
        db.session.commit()
        
    except Exception as e:
        db.session.rollback()
        flash('Failed to perform bulk action on vendors.', 'error')
    
    return redirect(url_for('admin.vendors'))

@admin_bp.route('/vendors/export')
@login_required
@admin_required
def export_vendors():
    """Export vendors data to CSV."""
    
    import csv
    from flask import make_response
    from io import StringIO
    
    output = StringIO()
    writer = csv.writer(output)
    
    # Write header
    writer.writerow(['ID', 'Business Name', 'Username', 'Email', 'Phone', 
                    'Is Verified', 'Is Active', 'Rating', 'Total Reviews', 
                    'Address', 'Created At'])
    
    # Write vendor data
    vendors = VendorProfile.query.join(User).all()
    for vendor in vendors:
        writer.writerow([
            vendor.vendor_id,
            vendor.business_name or '',
            vendor.user.username,
            vendor.user.email,
            vendor.user.phone or '',
            'Verified' if vendor.is_verified else 'Unverified',
            'Active' if vendor.user.is_active else 'Inactive',
            float(vendor.rating) if vendor.rating else 0.0,
            vendor.total_reviews,
            vendor.business_address or '',
            vendor.created_at.strftime('%Y-%m-%d %H:%M:%S') if vendor.created_at else ''
        ])
    
    # Create response
    response = make_response(output.getvalue())
    response.headers['Content-Type'] = 'text/csv'
    response.headers['Content-Disposition'] = 'attachment; filename=vendors_export.csv'
    
    return response