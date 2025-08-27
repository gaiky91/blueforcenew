"""
Authentication utilities for role-based access control
"""

from functools import wraps
from flask import abort, flash, redirect, url_for
from flask_login import current_user

def admin_required(f):
    """Decorator to require admin role."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated:
            flash('Please log in to access this page.', 'error')
            return redirect(url_for('auth.login'))
        
        if not current_user.is_admin():
            flash('Admin access required.', 'error')
            abort(403)
        
        return f(*args, **kwargs)
    return decorated_function

def vendor_required(f):
    """Decorator to require vendor role."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated:
            flash('Please log in to access this page.', 'error')
            return redirect(url_for('auth.login'))
        
        if not current_user.is_vendor():
            flash('Vendor access required.', 'error')
            abort(403)
        
        return f(*args, **kwargs)
    return decorated_function

def user_required(f):
    """Decorator to require regular user role."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated:
            flash('Please log in to access this page.', 'error')
            return redirect(url_for('auth.login'))
        
        if not current_user.is_regular_user():
            flash('User access required.', 'error')
            abort(403)
        
        return f(*args, **kwargs)
    return decorated_function

def same_user_or_admin_required(user_id):
    """Decorator to require same user or admin role."""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if not current_user.is_authenticated:
                flash('Please log in to access this page.', 'error')
                return redirect(url_for('auth.login'))
            
            if not (current_user.id == user_id or current_user.is_admin()):
                flash('Access denied.', 'error')
                abort(403)
            
            return f(*args, **kwargs)
        return decorated_function
    return decorator

def owns_vendor_profile_or_admin_required(vendor_id):
    """Decorator to require vendor ownership or admin role."""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if not current_user.is_authenticated:
                flash('Please log in to access this page.', 'error')
                return redirect(url_for('auth.login'))
            
            is_owner = (current_user.is_vendor() and 
                       current_user.vendor_profile and 
                       current_user.vendor_profile.vendor_id == vendor_id)
            
            if not (is_owner or current_user.is_admin()):
                flash('Access denied.', 'error')
                abort(403)
            
            return f(*args, **kwargs)
        return decorated_function
    return decorator

def check_user_permissions(user_id):
    """Check if current user can access another user's data."""
    if not current_user.is_authenticated:
        return False
    
    return current_user.id == user_id or current_user.is_admin()

def check_vendor_permissions(vendor_id):
    """Check if current user can access vendor data."""
    if not current_user.is_authenticated:
        return False
    
    if current_user.is_admin():
        return True
    
    if current_user.is_vendor() and current_user.vendor_profile:
        return current_user.vendor_profile.vendor_id == vendor_id
    
    return False

def get_user_redirect_url():
    """Get appropriate redirect URL based on user type."""
    if not current_user.is_authenticated:
        return url_for('main.index')
    
    if current_user.is_admin():
        return url_for('admin.dashboard')
    elif current_user.is_vendor():
        return url_for('vendor.dashboard')
    else:
        return url_for('user.dashboard')