"""
Authentication routes for login, registration, and logout
"""

from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user
from app import db
from app.models.user import User
from app.models.vendor import VendorProfile
from app.forms.auth_forms import LoginForm, UserRegistrationForm, VendorRegistrationForm

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    """User login."""
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))
    
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter(
            (User.username == form.username_or_email.data) | 
            (User.email == form.username_or_email.data)
        ).first()
        
        if user and user.check_password(form.password.data):
            if not user.is_active:
                flash('Your account has been deactivated. Please contact support.', 'error')
                return render_template('auth/login.html', form=form)
            
            login_user(user, remember=form.remember_me.data)
            next_page = request.args.get('next')
            
            if not next_page:
                if user.is_admin():
                    next_page = url_for('admin.dashboard')
                elif user.is_vendor():
                    next_page = url_for('vendor.dashboard')
                else:
                    next_page = url_for('user.dashboard')
            
            flash(f'Welcome back, {user.get_display_name()}!', 'success')
            return redirect(next_page)
        else:
            flash('Invalid username/email or password.', 'error')
    
    return render_template('auth/login.html', form=form)

@auth_bp.route('/register/user', methods=['GET', 'POST'])
def register_user():
    """User registration."""
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))
    
    form = UserRegistrationForm()
    if form.validate_on_submit():
        user = User(
            username=form.username.data,
            email=form.email.data,
            password=form.password.data,
            user_type='user',
            phone=form.phone.data
        )
        
        try:
            db.session.add(user)
            db.session.commit()
            flash('Registration successful! You can now log in.', 'success')
            return redirect(url_for('auth.login'))
        except Exception as e:
            db.session.rollback()
            flash('Registration failed. Please try again.', 'error')
    
    return render_template('auth/register_user.html', form=form)

@auth_bp.route('/register/vendor', methods=['GET', 'POST'])
def register_vendor():
    """Vendor registration."""
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))
    
    form = VendorRegistrationForm()
    if form.validate_on_submit():
        user = User(
            username=form.username.data,
            email=form.email.data,
            password=form.password.data,
            user_type='vendor',
            phone=form.phone.data
        )
        
        try:
            db.session.add(user)
            db.session.flush()  # Get user ID without committing
            
            # Create vendor profile
            vendor_profile = VendorProfile(
                user_id=user.id,
                business_name=form.business_name.data,
                business_description=form.business_description.data,
                business_address=form.business_address.data,
                primary_category_id=form.primary_category_id.data
            )
            
            db.session.add(vendor_profile)
            db.session.commit()
            
            flash('Vendor registration successful! You can now log in.', 'success')
            return redirect(url_for('auth.login'))
        except Exception as e:
            db.session.rollback()
            flash('Registration failed. Please try again.', 'error')
    
    return render_template('auth/register_vendor.html', form=form)

@auth_bp.route('/logout')
@login_required
def logout():
    """User logout."""
    logout_user()
    flash('You have been logged out successfully.', 'info')
    return redirect(url_for('main.index'))

@auth_bp.route('/choose-registration')
def choose_registration():
    """Choose registration type."""
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))
    
    return render_template('auth/choose_registration.html')