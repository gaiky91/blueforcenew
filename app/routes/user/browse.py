"""
User service browsing routes and business logic
"""

from flask import render_template, request, jsonify
from flask_login import login_required, current_user
from app import db
from app.models.user import User
from app.models.vendor import VendorProfile, VendorCategory
from app.models.category import Category
from app.models.employee import Employee
from app.models.service_request import ServiceRequest
from app.forms.user_forms import SearchForm
from app.utils.auth import user_required
from sqlalchemy import and_, or_
from . import user_bp

@user_bp.route('/vendor-debug')
def vendor_debug_dashboard():
    """Debug dashboard for vendor issues."""
    
    return '''
    <!DOCTYPE html>
    <html>
    <head>
        <title>Vendor Debug Dashboard</title>
        <style>
            body { font-family: Arial, sans-serif; margin: 40px; }
            .btn { display: inline-block; padding: 10px 20px; margin: 10px; background: #007bff; color: white; text-decoration: none; border-radius: 5px; }
            .btn:hover { background: #0056b3; }
            h1 { color: #333; }
        </style>
    </head>
    <body>
        <h1>🔧 Vendor Debug Dashboard</h1>
        <p>Use these tools to diagnose and fix vendor visibility issues:</p>
        
        <a href="/user/debug-vendors" class="btn">📊 Check Vendor Status</a>
        <a href="/user/quick-seed" class="btn">🌱 Seed Database</a>
        <a href="/user/browse" class="btn">👁️ Browse Vendors</a>
        <a href="/" class="btn">🏠 Home</a>
        
        <h2>Common Issues & Solutions:</h2>
        <ul>
            <li><strong>No vendors visible:</strong> Click "Check Vendor Status" first</li>
            <li><strong>Empty database:</strong> Click "Seed Database" to add sample vendors</li>
            <li><strong>Vendors not verified:</strong> The debug route will auto-fix this</li>
        </ul>
    </body>
    </html>
    '''

@user_bp.route('/quick-seed')
def quick_seed():
    """Quick seed route to add vendors if database is empty."""
    
    vendor_count = VendorProfile.query.count()
    
    if vendor_count == 0:
        from app.utils.seed import seed_database
        try:
            seed_database()
            return "<h2>✅ Database seeded successfully!</h2><p>Vendors have been added. <a href='/user/browse'>Check browse page</a></p>"
        except Exception as e:
            return f"<h2>❌ Seeding failed:</h2><p>{str(e)}</p>"
    else:
        return f"<h2>ℹ️ Database already has {vendor_count} vendors</h2><p><a href='/user/debug-vendors'>Check vendor status</a> | <a href='/user/browse'>Browse vendors</a></p>"

@user_bp.route('/debug-vendors')
def debug_vendors():
    """Debug route to check vendors in database - no login required for debugging."""
    
    # Get all vendors regardless of verification
    all_vendors = VendorProfile.query.join(
        User, VendorProfile.user_id == User.id
    ).all()
    
    # Get verified vendors
    verified_vendors = VendorProfile.query.join(
        User, VendorProfile.user_id == User.id
    ).filter(
        User.is_active == True,
        VendorProfile.is_verified == True
    ).all()
    
    debug_info = {
        'total_vendors': len(all_vendors),
        'verified_vendors': len(verified_vendors),
        'vendors': []
    }
    
    for vendor in all_vendors:
        debug_info['vendors'].append({
            'id': vendor.vendor_id,
            'name': vendor.business_name or 'Unnamed',
            'user_active': vendor.user.is_active if vendor.user else False,
            'is_verified': vendor.is_verified
        })
    
    # Auto-fix if no verified vendors
    if len(verified_vendors) == 0 and len(all_vendors) > 0:
        for vendor in all_vendors:
            vendor.is_verified = True
        db.session.commit()
        debug_info['auto_fixed'] = f"Auto-fixed {len(all_vendors)} vendors to verified status"
        
        # Recheck after fix
        verified_vendors = VendorProfile.query.join(
            User, VendorProfile.user_id == User.id
        ).filter(
            User.is_active == True,
            VendorProfile.is_verified == True
        ).all()
        debug_info['verified_vendors_after_fix'] = len(verified_vendors)
    
    import json
    return f"<pre>{json.dumps(debug_info, indent=2)}</pre>"

@user_bp.route('/browse')
@login_required
@user_required
def browse():
    """Browse available services with filtering and search."""
    
    # Get filter parameters
    category_filter = request.args.get('category', type=int)
    location_filter = request.args.get('location', '')
    search_query = request.args.get('search', '')
    sort_by = request.args.get('sort', 'rating')  # rating, price, newest
    page = request.args.get('page', 1, type=int)
    per_page = 12
    
    # Build query for vendors
    query = VendorProfile.query.join(
        User, VendorProfile.user_id == User.id
    ).filter(
        User.is_active == True,
        VendorProfile.is_verified == True
    )
    
    # Apply category filter
    if category_filter:
        query = query.join(VendorCategory).filter(
            VendorCategory.category_id == category_filter
        )
    
    # Apply location filter
    if location_filter:
        query = query.filter(
            VendorProfile.business_address.contains(location_filter)
        )
    
    # Apply search query
    if search_query:
        query = query.filter(
            or_(
                VendorProfile.business_name.contains(search_query),
                VendorProfile.business_description.contains(search_query)
            )
        )
    
    # Apply sorting
    if sort_by == 'rating':
        query = query.order_by(VendorProfile.rating.desc())
    elif sort_by == 'newest':
        query = query.order_by(VendorProfile.created_at.desc())
    elif sort_by == 'reviews':
        query = query.order_by(VendorProfile.total_reviews.desc())
    else:
        query = query.order_by(VendorProfile.rating.desc())
    
    # Paginate results
    vendors = query.paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    # Get all categories for filter dropdown
    categories = Category.query.filter_by(is_active=True).all()
    
    # Create search form
    search_form = SearchForm()
    if category_filter:
        search_form.category_id.data = category_filter
    if location_filter:
        search_form.location.data = location_filter
    if search_query:
        search_form.search_query.data = search_query
    
    return render_template('user/browse.html',
                         vendors=vendors,
                         categories=categories,
                         search_form=search_form,
                         current_filters={
                             'category': category_filter,
                             'location': location_filter,
                             'search': search_query,
                             'sort': sort_by
                         })

@user_bp.route('/vendor/<int:vendor_id>')
@login_required
@user_required
def vendor_profile(vendor_id):
    """View detailed vendor profile."""
    
    vendor = VendorProfile.query.join(
        User, VendorProfile.user_id == User.id
    ).filter(
        VendorProfile.vendor_id == vendor_id,
        User.is_active == True
    ).first_or_404()
    
    # Get vendor's service categories
    vendor_categories = vendor.get_categories()
    
    # Get recent reviews (completed service requests with ratings)
    recent_reviews = ServiceRequest.query.filter_by(
        vendor_id=vendor_id,
        status='completed'
    ).filter(
        ServiceRequest.rating.isnot(None)
    ).order_by(ServiceRequest.updated_at.desc()).limit(5).all()
    
    # Get vendor's employees - use proper query to filter active employees
    employees = Employee.query.filter_by(
        vendor_id=vendor_id,
        is_active=True
    ).all()
    
    # Calculate rating distribution
    rating_distribution = db.session.query(
        ServiceRequest.rating,
        db.func.count(ServiceRequest.rating).label('count')
    ).filter_by(
        vendor_id=vendor_id,
        status='completed'
    ).filter(
        ServiceRequest.rating.isnot(None)
    ).group_by(ServiceRequest.rating).all()
    
    rating_stats = {rating: count for rating, count in rating_distribution}
    
    return render_template('user/vendor_profile.html',
                         vendor=vendor,
                         vendor_categories=vendor_categories,
                         recent_reviews=recent_reviews,
                         employees=employees,
                         rating_stats=rating_stats)

@user_bp.route('/api/vendors/search')
@login_required
@user_required
def api_vendor_search():
    """API endpoint for vendor search with AJAX."""
    
    query = request.args.get('q', '')
    category_id = request.args.get('category', type=int)
    location = request.args.get('location', '')
    limit = request.args.get('limit', 10, type=int)
    
    # Build search query
    vendor_query = VendorProfile.query.join(
        User, VendorProfile.user_id == User.id
    ).filter(
        User.is_active == True,
        VendorProfile.is_verified == True
    )
    
    if query:
        vendor_query = vendor_query.filter(
            or_(
                VendorProfile.business_name.contains(query),
                VendorProfile.business_description.contains(query)
            )
        )
    
    if category_id:
        vendor_query = vendor_query.join(VendorCategory).filter(
            VendorCategory.category_id == category_id
        )
    
    if location:
        vendor_query = vendor_query.filter(
            VendorProfile.business_address.contains(location)
        )
    
    vendors = vendor_query.order_by(
        VendorProfile.rating.desc()
    ).limit(limit).all()
    
    return jsonify([{
        'vendor_id': vendor.vendor_id,
        'business_name': vendor.business_name,
        'business_description': vendor.business_description[:100] + '...' if len(vendor.business_description or '') > 100 else vendor.business_description,
        'rating': float(vendor.rating) if vendor.rating else 0.0,
        'total_reviews': vendor.total_reviews,
        'primary_category': vendor.primary_category.category_name if vendor.primary_category else None,
        'business_address': vendor.business_address
    } for vendor in vendors])

@user_bp.route('/categories')
@login_required
@user_required
def categories():
    """View all service categories."""
    
    # Get all active categories with vendor counts
    categories_with_counts = db.session.query(
        Category,
        db.func.count(VendorCategory.vendor_id).label('vendor_count')
    ).outerjoin(
        VendorCategory, Category.category_id == VendorCategory.category_id
    ).join(
        VendorProfile, VendorCategory.vendor_id == VendorProfile.vendor_id
    ).join(
        User, VendorProfile.user_id == User.id
    ).filter(
        Category.is_active == True,
        User.is_active == True,
        VendorProfile.is_verified == True
    ).group_by(Category.category_id).all()
    
    return render_template('user/categories.html',
                         categories_with_counts=categories_with_counts)