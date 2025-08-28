"""
Admin category management routes and business logic
"""

from flask import render_template, flash, redirect, url_for, request, jsonify
from flask_login import login_required, current_user
from app import db
from app.models.category import Category
from app.models.vendor import VendorCategory
from app.models.service_request import ServiceRequest
from app.utils.auth import admin_required
from . import admin_bp

@admin_bp.route('/categories')
@login_required
@admin_required
def categories():
    """List all categories with usage statistics."""
    
    # Get categories with vendor counts and service request counts
    categories_with_stats = db.session.query(
        Category,
        db.func.count(db.distinct(VendorCategory.vendor_id)).label('vendor_count'),
        db.func.count(db.distinct(ServiceRequest.request_id)).label('request_count')
    ).outerjoin(
        VendorCategory, Category.category_id == VendorCategory.category_id
    ).outerjoin(
        ServiceRequest, Category.category_id == ServiceRequest.category_id
    ).group_by(Category.category_id).order_by(Category.category_name).all()
    
    return render_template('admin/categories.html', 
                         categories_with_stats=categories_with_stats)

@admin_bp.route('/categories/new', methods=['GET', 'POST'])
@login_required
@admin_required
def create_category():
    """Create a new category."""
    
    if request.method == 'POST':
        category_name = request.form.get('category_name', '').strip()
        description = request.form.get('description', '').strip()
        
        if not category_name:
            flash('Category name is required.', 'error')
            return render_template('admin/category_form.html')
        
        # Check if category already exists
        existing_category = Category.query.filter_by(category_name=category_name).first()
        if existing_category:
            flash('A category with this name already exists.', 'error')
            return render_template('admin/category_form.html', 
                                 category_name=category_name,
                                 description=description)
        
        try:
            category = Category(
                category_name=category_name,
                description=description if description else None
            )
            db.session.add(category)
            db.session.commit()
            
            flash(f'Category "{category_name}" has been created successfully.', 'success')
            return redirect(url_for('admin.categories'))
            
        except Exception as e:
            db.session.rollback()
            flash('Failed to create category.', 'error')
            return render_template('admin/category_form.html',
                                 category_name=category_name,
                                 description=description)
    
    return render_template('admin/category_form.html')

@admin_bp.route('/categories/<int:category_id>/edit', methods=['GET', 'POST'])
@login_required
@admin_required
def edit_category(category_id):
    """Edit an existing category."""
    
    category = Category.query.get_or_404(category_id)
    
    if request.method == 'POST':
        category_name = request.form.get('category_name', '').strip()
        description = request.form.get('description', '').strip()
        is_active = 'is_active' in request.form
        
        if not category_name:
            flash('Category name is required.', 'error')
            return render_template('admin/category_form.html', category=category)
        
        # Check if another category with this name exists
        existing_category = Category.query.filter(
            Category.category_name == category_name,
            Category.category_id != category_id
        ).first()
        
        if existing_category:
            flash('A category with this name already exists.', 'error')
            return render_template('admin/category_form.html', category=category)
        
        try:
            category.category_name = category_name
            category.description = description if description else None
            category.is_active = is_active
            db.session.commit()
            
            flash(f'Category "{category_name}" has been updated successfully.', 'success')
            return redirect(url_for('admin.categories'))
            
        except Exception as e:
            db.session.rollback()
            flash('Failed to update category.', 'error')
    
    return render_template('admin/category_form.html', category=category)

@admin_bp.route('/categories/<int:category_id>/toggle-status', methods=['POST'])
@login_required
@admin_required
def toggle_category_status(category_id):
    """Toggle category active status."""
    
    category = Category.query.get_or_404(category_id)
    
    try:
        category.is_active = not category.is_active
        db.session.commit()
        
        status = 'activated' if category.is_active else 'deactivated'
        flash(f'Category "{category.category_name}" has been {status}.', 'success')
        
    except Exception as e:
        db.session.rollback()
        flash('Failed to update category status.', 'error')
    
    return redirect(url_for('admin.categories'))

@admin_bp.route('/categories/<int:category_id>/delete', methods=['POST'])
@login_required
@admin_required
def delete_category(category_id):
    """Delete a category."""
    
    category = Category.query.get_or_404(category_id)
    
    # Check if category is being used by vendors
    vendor_count = VendorCategory.query.filter_by(category_id=category_id).count()
    if vendor_count > 0:
        flash(f'Cannot delete category "{category.category_name}" because it is being used by {vendor_count} vendor(s).', 'error')
        return redirect(url_for('admin.categories'))
    
    # Check if category has service requests
    request_count = ServiceRequest.query.filter_by(category_id=category_id).count()
    if request_count > 0:
        flash(f'Cannot delete category "{category.category_name}" because it has {request_count} associated service request(s).', 'error')
        return redirect(url_for('admin.categories'))
    
    try:
        category_name = category.category_name
        db.session.delete(category)
        db.session.commit()
        
        flash(f'Category "{category_name}" has been deleted successfully.', 'success')
        
    except Exception as e:
        db.session.rollback()
        flash('Failed to delete category.', 'error')
    
    return redirect(url_for('admin.categories'))

@admin_bp.route('/categories/<int:category_id>')
@login_required
@admin_required
def category_detail(category_id):
    """View detailed category information."""
    
    category = Category.query.get_or_404(category_id)
    
    # Get vendors in this category
    vendors = db.session.query(
        VendorCategory.vendor_id,
        VendorCategory.vendor_profile
    ).filter_by(category_id=category_id).all()
    
    # Get recent service requests in this category
    recent_requests = ServiceRequest.query.filter_by(
        category_id=category_id
    ).order_by(ServiceRequest.created_at.desc()).limit(10).all()
    
    # Get statistics
    total_vendors = len(vendors)
    total_requests = ServiceRequest.query.filter_by(category_id=category_id).count()
    completed_requests = ServiceRequest.query.filter_by(
        category_id=category_id, status='completed'
    ).count()
    
    stats = {
        'total_vendors': total_vendors,
        'total_requests': total_requests,
        'completed_requests': completed_requests
    }
    
    return render_template('admin/category_detail.html',
                         category=category,
                         vendors=[v.vendor_profile for v in vendors],
                         recent_requests=recent_requests,
                         stats=stats)

@admin_bp.route('/categories/bulk-action', methods=['POST'])
@login_required
@admin_required
def bulk_category_action():
    """Perform bulk actions on categories."""
    
    category_ids = request.form.getlist('category_ids')
    action = request.form.get('action')
    
    if not category_ids:
        flash('No categories selected.', 'error')
        return redirect(url_for('admin.categories'))
    
    try:
        categories = Category.query.filter(Category.category_id.in_(category_ids)).all()
        
        if action == 'activate':
            for category in categories:
                category.is_active = True
            flash(f'{len(categories)} categories have been activated.', 'success')
        elif action == 'deactivate':
            for category in categories:
                category.is_active = False
            flash(f'{len(categories)} categories have been deactivated.', 'success')
        
        db.session.commit()
        
    except Exception as e:
        db.session.rollback()
        flash('Failed to perform bulk action on categories.', 'error')
    
    return redirect(url_for('admin.categories'))