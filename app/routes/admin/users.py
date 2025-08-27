"""
Admin user management routes and business logic
"""

from flask import render_template, flash, redirect, url_for, request, jsonify
from flask_login import login_required, current_user
from app import db
from app.models.user import User
from app.models.service_request import ServiceRequest
from app.utils.auth import admin_required
from . import admin_bp

@admin_bp.route('/users')
@login_required
@admin_required
def users():
    """List all users with pagination and filtering."""
    
    page = request.args.get('page', 1, type=int)
    search = request.args.get('search', '')
    user_type = request.args.get('user_type', '')
    status = request.args.get('status', '')
    
    query = User.query
    
    # Apply filters
    if search:
        query = query.filter(
            (User.username.contains(search)) |
            (User.email.contains(search))
        )
    
    if user_type and user_type != 'all':
        query = query.filter_by(user_type=user_type)
    
    if status == 'active':
        query = query.filter_by(is_active=True)
    elif status == 'inactive':
        query = query.filter_by(is_active=False)
    
    # Paginate results
    users = query.order_by(User.created_at.desc()).paginate(
        page=page, per_page=20, error_out=False
    )
    
    return render_template('admin/users.html', users=users,
                         search=search, user_type=user_type, status=status)

@admin_bp.route('/users/<int:user_id>')
@login_required
@admin_required
def user_detail(user_id):
    """View detailed user information."""
    
    user = User.query.get_or_404(user_id)
    
    # Get user's service requests
    service_requests = ServiceRequest.query.filter_by(user_id=user_id).order_by(
        ServiceRequest.created_at.desc()
    ).limit(10).all()
    
    # Get statistics
    total_requests = ServiceRequest.query.filter_by(user_id=user_id).count()
    completed_requests = ServiceRequest.query.filter_by(
        user_id=user_id, status='completed'
    ).count()
    cancelled_requests = ServiceRequest.query.filter_by(
        user_id=user_id, status='cancelled'
    ).count()
    
    stats = {
        'total_requests': total_requests,
        'completed_requests': completed_requests,
        'cancelled_requests': cancelled_requests
    }
    
    return render_template('admin/user_detail.html', user=user,
                         service_requests=service_requests, stats=stats)

@admin_bp.route('/users/<int:user_id>/toggle-status', methods=['POST'])
@login_required
@admin_required
def toggle_user_status(user_id):
    """Toggle user active status."""
    
    user = User.query.get_or_404(user_id)
    
    # Prevent admin from deactivating themselves
    if user.id == current_user.id:
        flash('You cannot deactivate your own account.', 'error')
        return redirect(url_for('admin.user_detail', user_id=user_id))
    
    try:
        user.is_active = not user.is_active
        db.session.commit()
        
        status = 'activated' if user.is_active else 'deactivated'
        flash(f'User {user.username} has been {status}.', 'success')
        
    except Exception as e:
        db.session.rollback()
        flash('Failed to update user status.', 'error')
    
    return redirect(url_for('admin.user_detail', user_id=user_id))

@admin_bp.route('/users/<int:user_id>/delete', methods=['POST'])
@login_required
@admin_required
def delete_user(user_id):
    """Delete a user account."""
    
    user = User.query.get_or_404(user_id)
    
    # Prevent admin from deleting themselves
    if user.id == current_user.id:
        flash('You cannot delete your own account.', 'error')
        return redirect(url_for('admin.user_detail', user_id=user_id))
    
    # Prevent deleting users with active service requests
    active_requests = ServiceRequest.query.filter_by(
        user_id=user_id,
        status='in_progress'
    ).count()
    
    if active_requests > 0:
        flash('Cannot delete user with active service requests.', 'error')
        return redirect(url_for('admin.user_detail', user_id=user_id))
    
    try:
        # Delete user (cascade will handle related records)
        db.session.delete(user)
        db.session.commit()
        
        flash(f'User {user.username} has been deleted.', 'success')
        return redirect(url_for('admin.users'))
        
    except Exception as e:
        db.session.rollback()
        flash('Failed to delete user.', 'error')
        return redirect(url_for('admin.user_detail', user_id=user_id))

@admin_bp.route('/users/export')
@login_required
@admin_required
def export_users():
    """Export users data to CSV."""
    
    import csv
    from flask import make_response
    from io import StringIO
    
    output = StringIO()
    writer = csv.writer(output)
    
    # Write header
    writer.writerow(['ID', 'Username', 'Email', 'User Type', 'Phone', 
                    'Is Active', 'Created At'])
    
    # Write user data
    users = User.query.all()
    for user in users:
        writer.writerow([
            user.id,
            user.username,
            user.email,
            user.user_type,
            user.phone or '',
            'Active' if user.is_active else 'Inactive',
            user.created_at.strftime('%Y-%m-%d %H:%M:%S') if user.created_at else ''
        ])
    
    # Create response
    response = make_response(output.getvalue())
    response.headers['Content-Type'] = 'text/csv'
    response.headers['Content-Disposition'] = 'attachment; filename=users_export.csv'
    
    return response