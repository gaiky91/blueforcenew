"""
API routes for REST endpoints
"""

from flask import Blueprint, jsonify, request
from flask_login import login_required, current_user
from app import db
from app.models.user import User
from app.models.vendor import VendorProfile
from app.models.category import Category
from app.models.service_request import ServiceRequest
from app.utils.auth import admin_required, vendor_required

api_bp = Blueprint('api', __name__)

@api_bp.route('/categories')
def get_categories():
    """Get all active categories."""
    categories = Category.query.filter_by(is_active=True).all()
    return jsonify([cat.to_dict() for cat in categories])

@api_bp.route('/vendors')
def get_vendors():
    """Get all active vendors."""
    vendors = VendorProfile.query.join(User).filter(User.is_active == True).all()
    return jsonify([vendor.to_dict() for vendor in vendors])

@api_bp.route('/vendors/category/<int:category_id>')
def get_vendors_by_category(category_id):
    """Get vendors by category."""
    vendors = VendorProfile.query.join(User).join(
        VendorProfile.vendor_categories
    ).filter(
        User.is_active == True,
        VendorProfile.vendor_categories.any(category_id=category_id)
    ).all()
    return jsonify([vendor.to_dict() for vendor in vendors])

@api_bp.route('/vendor/<int:vendor_id>')
def get_vendor_detail(vendor_id):
    """Get vendor details."""
    vendor = VendorProfile.query.join(User).filter(
        VendorProfile.vendor_id == vendor_id,
        User.is_active == True
    ).first_or_404()
    return jsonify(vendor.to_dict())

@api_bp.route('/service-requests', methods=['POST'])
@login_required
def create_service_request():
    """Create a new service request."""
    if current_user.is_vendor() or current_user.is_admin():
        return jsonify({'error': 'Only regular users can create service requests'}), 403
    
    data = request.get_json()
    
    try:
        service_request = ServiceRequest(
            user_id=current_user.id,
            vendor_id=data['vendor_id'],
            service_description=data['service_description'],
            category_id=data.get('category_id'),
            requested_date=data.get('requested_date'),
            requested_time=data.get('requested_time')
        )
        
        db.session.add(service_request)
        db.session.commit()
        
        return jsonify(service_request.to_dict()), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to create service request'}), 500

@api_bp.route('/service-requests/<int:request_id>/status', methods=['PUT'])
@login_required
def update_request_status(request_id):
    """Update service request status."""
    service_request = ServiceRequest.query.get_or_404(request_id)
    
    # Check permissions
    if current_user.is_vendor():
        if service_request.vendor_id != current_user.vendor_profile.vendor_id:
            return jsonify({'error': 'Unauthorized'}), 403
    elif not current_user.is_admin() and service_request.user_id != current_user.id:
        return jsonify({'error': 'Unauthorized'}), 403
    
    data = request.get_json()
    new_status = data.get('status')
    
    try:
        if new_status == 'accepted':
            success = service_request.accept_request()
        elif new_status == 'in_progress':
            success = service_request.start_service()
        elif new_status == 'completed':
            success = service_request.complete_service(data.get('total_amount'))
        elif new_status == 'cancelled':
            success = service_request.cancel_request()
        else:
            return jsonify({'error': 'Invalid status'}), 400
        
        if success:
            db.session.commit()
            return jsonify(service_request.to_dict())
        else:
            return jsonify({'error': 'Status update not allowed'}), 400
            
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to update status'}), 500

@api_bp.route('/service-requests/<int:request_id>/review', methods=['POST'])
@login_required
def add_review(request_id):
    """Add review to completed service."""
    service_request = ServiceRequest.query.get_or_404(request_id)
    
    # Only the user who made the request can review
    if service_request.user_id != current_user.id:
        return jsonify({'error': 'Unauthorized'}), 403
    
    data = request.get_json()
    rating = data.get('rating')
    review_text = data.get('review_text')
    
    try:
        success = service_request.add_review(rating, review_text)
        if success:
            db.session.commit()
            return jsonify(service_request.to_dict())
        else:
            return jsonify({'error': 'Review not allowed'}), 400
            
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to add review'}), 500

@api_bp.errorhandler(404)
def not_found(error):
    """API 404 error handler."""
    return jsonify({'error': 'Resource not found'}), 404

@api_bp.errorhandler(403)
def forbidden(error):
    """API 403 error handler."""
    return jsonify({'error': 'Access forbidden'}), 403

@api_bp.errorhandler(500)
def internal_error(error):
    """API 500 error handler."""
    return jsonify({'error': 'Internal server error'}), 500