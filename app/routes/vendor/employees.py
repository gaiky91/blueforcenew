"""
Vendor employee management routes and business logic
"""

from flask import render_template, flash, redirect, url_for, request, jsonify
from flask_login import login_required, current_user
from app import db
from app.models.employee import Employee
from app.models.category import Category
from app.forms.vendor_forms import EmployeeForm
from app.utils.auth import vendor_required
from . import vendor_bp

@vendor_bp.route('/employees')
@login_required
@vendor_required
def employees():
    """Employee management dashboard."""
    
    vendor_profile = current_user.vendor_profile
    
    # Get search and filter parameters
    search = request.args.get('search', '')
    category_filter = request.args.get('category', '')
    status_filter = request.args.get('status', '')
    
    # Build query
    query = Employee.query.filter_by(vendor_id=vendor_profile.vendor_id)
    
    # Apply filters
    if search:
        query = query.filter(Employee.emp_name.contains(search))
    
    if category_filter and category_filter != 'all':
        query = query.filter_by(category_id=int(category_filter))
    
    if status_filter == 'active':
        query = query.filter_by(is_active=True)
    elif status_filter == 'inactive':
        query = query.filter_by(is_active=False)
    
    # Get employees with pagination
    page = request.args.get('page', 1, type=int)
    employees = query.order_by(Employee.created_at.desc()).paginate(
        page=page, per_page=10, error_out=False
    )
    
    # Get categories for filter dropdown
    categories = Category.query.filter_by(is_active=True).all()
    
    # Get statistics
    total_employees = Employee.query.filter_by(
        vendor_id=vendor_profile.vendor_id
    ).count()
    
    active_employees = Employee.query.filter_by(
        vendor_id=vendor_profile.vendor_id,
        is_active=True
    ).count()
    
    stats = {
        'total_employees': total_employees,
        'active_employees': active_employees,
        'inactive_employees': total_employees - active_employees
    }
    
    return render_template('vendor/employees.html',
                         employees=employees,
                         categories=categories,
                         search=search,
                         category_filter=category_filter,
                         status_filter=status_filter,
                         stats=stats)

@vendor_bp.route('/employees/add', methods=['GET', 'POST'])
@login_required
@vendor_required
def add_employee():
    """Add new employee."""
    
    vendor_profile = current_user.vendor_profile
    form = EmployeeForm()
    
    if form.validate_on_submit():
        try:
            employee = Employee(
                emp_name=form.emp_name.data,
                vendor_id=vendor_profile.vendor_id,
                category_id=form.category_id.data if form.category_id.data != 0 else None,
                phone=form.phone.data,
                email=form.email.data
            )
            
            db.session.add(employee)
            db.session.commit()
            
            flash(f'Employee {employee.emp_name} has been added successfully!', 'success')
            return redirect(url_for('vendor.employees'))
            
        except Exception as e:
            db.session.rollback()
            flash('Failed to add employee. Please try again.', 'error')
    
    return render_template('vendor/add_employee.html', form=form)

@vendor_bp.route('/employees/<int:emp_id>')
@login_required
@vendor_required
def employee_detail(emp_id):
    """View employee details."""
    
    vendor_profile = current_user.vendor_profile
    employee = Employee.query.filter_by(
        emp_id=emp_id,
        vendor_id=vendor_profile.vendor_id
    ).first_or_404()
    
    return render_template('vendor/employee_detail.html', employee=employee)

@vendor_bp.route('/employees/<int:emp_id>/edit', methods=['GET', 'POST'])
@login_required
@vendor_required
def edit_employee(emp_id):
    """Edit employee details."""
    
    vendor_profile = current_user.vendor_profile
    employee = Employee.query.filter_by(
        emp_id=emp_id,
        vendor_id=vendor_profile.vendor_id
    ).first_or_404()
    
    form = EmployeeForm(obj=employee)
    
    if form.validate_on_submit():
        try:
            employee.emp_name = form.emp_name.data
            employee.category_id = form.category_id.data if form.category_id.data != 0 else None
            employee.phone = form.phone.data
            employee.email = form.email.data
            
            db.session.commit()
            
            flash(f'Employee {employee.emp_name} has been updated successfully!', 'success')
            return redirect(url_for('vendor.employee_detail', emp_id=employee.emp_id))
            
        except Exception as e:
            db.session.rollback()
            flash('Failed to update employee. Please try again.', 'error')
    
    return render_template('vendor/edit_employee.html', form=form, employee=employee)

@vendor_bp.route('/employees/<int:emp_id>/toggle-status', methods=['POST'])
@login_required
@vendor_required
def toggle_employee_status(emp_id):
    """Toggle employee active status."""
    
    vendor_profile = current_user.vendor_profile
    employee = Employee.query.filter_by(
        emp_id=emp_id,
        vendor_id=vendor_profile.vendor_id
    ).first_or_404()
    
    try:
        employee.is_active = not employee.is_active
        db.session.commit()
        
        status = 'activated' if employee.is_active else 'deactivated'
        flash(f'Employee {employee.emp_name} has been {status}.', 'success')
        
    except Exception as e:
        db.session.rollback()
        flash('Failed to update employee status.', 'error')
    
    return redirect(url_for('vendor.employee_detail', emp_id=emp_id))

@vendor_bp.route('/employees/<int:emp_id>/delete', methods=['POST'])
@login_required
@vendor_required
def delete_employee(emp_id):
    """Delete employee."""
    
    vendor_profile = current_user.vendor_profile
    employee = Employee.query.filter_by(
        emp_id=emp_id,
        vendor_id=vendor_profile.vendor_id
    ).first_or_404()
    
    try:
        employee_name = employee.emp_name
        db.session.delete(employee)
        db.session.commit()
        
        flash(f'Employee {employee_name} has been deleted.', 'success')
        return redirect(url_for('vendor.employees'))
        
    except Exception as e:
        db.session.rollback()
        flash('Failed to delete employee.', 'error')
        return redirect(url_for('vendor.employee_detail', emp_id=emp_id))

@vendor_bp.route('/employees/export')
@login_required
@vendor_required
def export_employees():
    """Export employees data to CSV."""
    
    import csv
    from flask import make_response
    from io import StringIO
    
    vendor_profile = current_user.vendor_profile
    
    output = StringIO()
    writer = csv.writer(output)
    
    # Write header
    writer.writerow(['Employee ID', 'Name', 'Category', 'Phone', 'Email', 
                    'Status', 'Created Date'])
    
    # Write employee data
    employees = Employee.query.filter_by(vendor_id=vendor_profile.vendor_id).all()
    for employee in employees:
        writer.writerow([
            employee.emp_id,
            employee.emp_name,
            employee.category.category_name if employee.category else 'No Category',
            employee.phone or '',
            employee.email or '',
            'Active' if employee.is_active else 'Inactive',
            employee.created_at.strftime('%Y-%m-%d') if employee.created_at else ''
        ])
    
    # Create response
    response = make_response(output.getvalue())
    response.headers['Content-Type'] = 'text/csv'
    response.headers['Content-Disposition'] = f'attachment; filename=employees_{vendor_profile.business_name or "vendor"}.csv'
    
    return response

# API endpoints for AJAX operations
@vendor_bp.route('/api/employees/bulk-action', methods=['POST'])
@login_required
@vendor_required
def bulk_employee_action():
    """Perform bulk actions on employees."""
    
    vendor_profile = current_user.vendor_profile
    data = request.get_json()
    
    action = data.get('action')
    employee_ids = data.get('employee_ids', [])
    
    if not action or not employee_ids:
        return jsonify({'error': 'Invalid action or employee IDs'}), 400
    
    try:
        employees = Employee.query.filter(
            Employee.emp_id.in_(employee_ids),
            Employee.vendor_id == vendor_profile.vendor_id
        ).all()
        
        if action == 'activate':
            for employee in employees:
                employee.is_active = True
            message = f'{len(employees)} employee(s) activated successfully'
            
        elif action == 'deactivate':
            for employee in employees:
                employee.is_active = False
            message = f'{len(employees)} employee(s) deactivated successfully'
            
        elif action == 'delete':
            for employee in employees:
                db.session.delete(employee)
            message = f'{len(employees)} employee(s) deleted successfully'
            
        else:
            return jsonify({'error': 'Invalid action'}), 400
        
        db.session.commit()
        return jsonify({'message': message})
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Bulk action failed'}), 500