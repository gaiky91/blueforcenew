"""
Vendor category management routes and business logic
"""

from flask import render_template, flash, redirect, url_for, request, jsonify
from flask_login import login_required, current_user
from app import db
from app.models.category import Category
from app.models.vendor import VendorCategory
from app.models.service_request import ServiceRequest
from app.forms.vendor_forms import VendorCategoryForm, CategoryForm
from app.utils.auth import vendor_required
from . import vendor_bp

@vendor_bp.route('/categories')
@login_required
@vendor_required
def categories():
    """Vendor category management dashboard."""
    
    vendor_profile = current_user.vendor_profile
    
    # Get vendor's current categories
    vendor_categories = VendorCategory.query.filter_by(
        vendor_id=vendor_profile.vendor_id
    ).all()
    
    # Get all available categories
    all_categories = Category.query.filter_by(is_active=True).all()
    
    # Categories the vendor can add (not already assigned)
    assigned_category_ids = [vc.category_id for vc in vendor_categories]
    available_categories = [cat for cat in all_categories 
                          if cat.category_id not in assigned_category_ids]
    
    # Form for adding new category
    add_category_form = VendorCategoryForm(vendor_categories=vendor_categories)
    
    # Form for creating new category (if vendor wants to suggest one)
    new_category_form = CategoryForm()
    
    return render_template('vendor/categories.html',
                         vendor_categories=vendor_categories,
                         available_categories=available_categories,
                         add_category_form=add_category_form,
                         new_category_form=new_category_form,
                         vendor_profile=vendor_profile)

@vendor_bp.route('/categories/add', methods=['POST'])
@login_required
@vendor_required
def add_category():
    """Add a category to vendor's services."""
    
    vendor_profile = current_user.vendor_profile
    vendor_categories = VendorCategory.query.filter_by(
        vendor_id=vendor_profile.vendor_id
    ).all()
    
    form = VendorCategoryForm(vendor_categories=vendor_categories)
    
    if form.validate_on_submit():
        category_id = form.category_ids.data
        
        if category_id == 0:
            flash('Please select a valid category.', 'error')
            return redirect(url_for('vendor.categories'))
        
        try:
            # Check if already exists
            existing = VendorCategory.query.filter_by(
                vendor_id=vendor_profile.vendor_id,
                category_id=category_id
            ).first()
            
            if existing:
                flash('You already provide this service category.', 'warning')
                return redirect(url_for('vendor.categories'))
            
            # Add new vendor category
            vendor_category = VendorCategory(
                vendor_id=vendor_profile.vendor_id,
                category_id=category_id
            )
            
            db.session.add(vendor_category)
            db.session.commit()
            
            category = Category.query.get(category_id)
            flash(f'Successfully added {category.category_name} to your services!', 'success')
            
        except Exception as e:
            db.session.rollback()
            flash('Failed to add category. Please try again.', 'error')
    else:
        for field, errors in form.errors.items():
            for error in errors:
                flash(f'{field}: {error}', 'error')
    
    return redirect(url_for('vendor.categories'))

@vendor_bp.route('/categories/<int:category_id>/remove', methods=['POST'])
@login_required
@vendor_required
def remove_category(category_id):
    """Remove a category from vendor's services."""
    
    vendor_profile = current_user.vendor_profile
    
    # Check if this is the primary category
    if vendor_profile.primary_category_id == category_id:
        flash('Cannot remove your primary service category. Please change your primary category first.', 'error')
        return redirect(url_for('vendor.categories'))
    
    vendor_category = VendorCategory.query.filter_by(
        vendor_id=vendor_profile.vendor_id,
        category_id=category_id
    ).first_or_404()
    
    try:
        category_name = vendor_category.category.category_name
        db.session.delete(vendor_category)
        db.session.commit()
        
        flash(f'Removed {category_name} from your services.', 'success')
        
    except Exception as e:
        db.session.rollback()
        flash('Failed to remove category. Please try again.', 'error')
    
    return redirect(url_for('vendor.categories'))

@vendor_bp.route('/categories/suggest', methods=['POST'])
@login_required
@vendor_required
def suggest_category():
    """Suggest a new category for admin approval."""
    
    form = CategoryForm()
    
    if form.validate_on_submit():
        try:
            # Check if category already exists
            existing = Category.query.filter_by(
                category_name=form.category_name.data
            ).first()
            
            if existing:
                flash('This category already exists in the system.', 'warning')
                return redirect(url_for('vendor.categories'))
            
            # For now, we'll create it directly (in production, this might go to admin approval)
            new_category = Category(
                category_name=form.category_name.data,
                description=form.description.data
            )
            
            db.session.add(new_category)
            db.session.flush()  # Get the ID
            
            # Automatically add it to vendor's categories
            vendor_category = VendorCategory(
                vendor_id=current_user.vendor_profile.vendor_id,
                category_id=new_category.category_id
            )
            
            db.session.add(vendor_category)
            db.session.commit()
            
            flash(f'Successfully created and added {new_category.category_name} to your services!', 'success')
            
        except Exception as e:
            db.session.rollback()
            flash('Failed to create category. Please try again.', 'error')
    else:
        for field, errors in form.errors.items():
            for error in errors:
                flash(f'{field}: {error}', 'error')
    
    return redirect(url_for('vendor.categories'))

@vendor_bp.route('/categories/set-primary/<int:category_id>', methods=['POST'])
@login_required
@vendor_required
def set_primary_category(category_id):
    """Set a category as the primary category."""
    
    vendor_profile = current_user.vendor_profile
    
    # Check if vendor provides this category
    vendor_category = VendorCategory.query.filter_by(
        vendor_id=vendor_profile.vendor_id,
        category_id=category_id
    ).first()
    
    if not vendor_category:
        flash('You must first add this category to your services.', 'error')
        return redirect(url_for('vendor.categories'))
    
    try:
        vendor_profile.primary_category_id = category_id
        db.session.commit()
        
        category = Category.query.get(category_id)
        flash(f'Set {category.category_name} as your primary service category.', 'success')
        
    except Exception as e:
        db.session.rollback()
        flash('Failed to update primary category. Please try again.', 'error')
    
    return redirect(url_for('vendor.categories'))

# API endpoints for AJAX operations
@vendor_bp.route('/api/categories/search')
@login_required
@vendor_required
def search_categories():
    """Search available categories."""
    
    query = request.args.get('q', '')
    vendor_profile = current_user.vendor_profile
    
    # Get assigned category IDs
    assigned_category_ids = [vc.category_id for vc in vendor_profile.vendor_categories]
    
    # Search categories not already assigned
    categories = Category.query.filter(
        Category.is_active == True,
        Category.category_name.contains(query),
        ~Category.category_id.in_(assigned_category_ids)
    ).limit(10).all()
    
    return jsonify([{
        'id': cat.category_id,
        'name': cat.category_name,
        'description': cat.description
    } for cat in categories])

@vendor_bp.route('/api/categories/stats')
@login_required
@vendor_required
def category_stats():
    """Get category statistics for vendor."""
    
    vendor_profile = current_user.vendor_profile
    
    # Get service request counts by category
    
    category_stats = db.session.query(
        Category.category_name,
        db.func.count(ServiceRequest.request_id).label('request_count'),
        db.func.avg(ServiceRequest.rating).label('avg_rating')
    ).join(
        VendorCategory, Category.category_id == VendorCategory.category_id
    ).outerjoin(
        ServiceRequest, 
        (ServiceRequest.category_id == Category.category_id) & 
        (ServiceRequest.vendor_id == vendor_profile.vendor_id)
    ).filter(
        VendorCategory.vendor_id == vendor_profile.vendor_id
    ).group_by(
        Category.category_id, Category.category_name
    ).all()
    
    return jsonify([{
        'category_name': stat.category_name,
        'request_count': stat.request_count or 0,
        'avg_rating': float(stat.avg_rating) if stat.avg_rating else 0.0
    } for stat in category_stats])