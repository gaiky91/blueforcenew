"""
Main routes for landing page and general navigation
"""

from flask import Blueprint, render_template, redirect, url_for, flash
from flask_login import current_user

main_bp = Blueprint('main', __name__)

@main_bp.route('/')
def index():
    """Landing page."""
    if current_user.is_authenticated:
        # Redirect authenticated users to their respective dashboards
        if current_user.is_admin():
            return redirect(url_for('admin.dashboard'))
        elif current_user.is_vendor():
            return redirect(url_for('vendor.dashboard'))
        else:
            return redirect(url_for('user.dashboard'))
    
    return render_template('index.html')

@main_bp.route('/about')
def about():
    """About page."""
    return render_template('main/about.html')

@main_bp.route('/contact')
def contact():
    """Contact page."""
    return render_template('main/contact.html')

@main_bp.route('/terms')
def terms():
    """Terms of service page."""
    return render_template('main/terms.html')

@main_bp.route('/privacy')
def privacy():
    """Privacy policy page."""
    return render_template('main/privacy.html')