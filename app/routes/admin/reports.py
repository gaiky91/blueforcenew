"""
Admin reports and analytics routes
"""

from flask import render_template, request, jsonify, make_response
from flask_login import login_required, current_user
from app import db
from app.models.user import User
from app.models.vendor import VendorProfile
from app.models.service_request import ServiceRequest
from app.models.category import Category
from app.utils.auth import admin_required
from datetime import datetime, timedelta
from sqlalchemy import func, and_, extract
from . import admin_bp

@admin_bp.route('/reports')
@login_required
@admin_required
def reports():
    """Main reports dashboard."""
    
    # Get date range from request (default to last 30 days)
    end_date = datetime.now()
    start_date = end_date - timedelta(days=30)
    
    date_filter = request.args.get('date_range', '30_days')
    if date_filter == '7_days':
        start_date = end_date - timedelta(days=7)
    elif date_filter == '90_days':
        start_date = end_date - timedelta(days=90)
    elif date_filter == '1_year':
        start_date = end_date - timedelta(days=365)
    
    # User registration trends
    user_registrations = db.session.query(
        func.date(User.created_at).label('date'),
        func.count(User.id).label('count')
    ).filter(
        User.created_at >= start_date,
        User.user_type == 'user'
    ).group_by(func.date(User.created_at)).order_by('date').all()
    
    # Vendor registration trends
    vendor_registrations = db.session.query(
        func.date(VendorProfile.created_at).label('date'),
        func.count(VendorProfile.vendor_id).label('count')
    ).filter(
        VendorProfile.created_at >= start_date
    ).group_by(func.date(VendorProfile.created_at)).order_by('date').all()
    
    # Service request trends
    service_requests = db.session.query(
        func.date(ServiceRequest.created_at).label('date'),
        func.count(ServiceRequest.request_id).label('count')
    ).filter(
        ServiceRequest.created_at >= start_date
    ).group_by(func.date(ServiceRequest.created_at)).order_by('date').all()
    
    # Category popularity
    category_stats = db.session.query(
        Category.category_name,
        func.count(ServiceRequest.request_id).label('request_count')
    ).join(ServiceRequest).filter(
        ServiceRequest.created_at >= start_date
    ).group_by(Category.category_id).order_by('request_count desc').limit(10).all()
    
    # Top performing vendors
    top_vendors = db.session.query(
        VendorProfile.business_name,
        VendorProfile.rating,
        func.count(ServiceRequest.request_id).label('total_requests'),
        func.count(
            func.case([(ServiceRequest.status == 'completed', 1)])
        ).label('completed_requests')
    ).join(ServiceRequest).filter(
        ServiceRequest.created_at >= start_date
    ).group_by(VendorProfile.vendor_id).order_by('completed_requests desc').limit(10).all()
    
    # Service request status distribution
    status_distribution = db.session.query(
        ServiceRequest.status,
        func.count(ServiceRequest.request_id).label('count')
    ).filter(
        ServiceRequest.created_at >= start_date
    ).group_by(ServiceRequest.status).all()
    
    return render_template('admin/reports.html',
                         user_registrations=user_registrations,
                         vendor_registrations=vendor_registrations,
                         service_requests=service_requests,
                         category_stats=category_stats,
                         top_vendors=top_vendors,
                         status_distribution=status_distribution,
                         date_filter=date_filter)

@admin_bp.route('/reports/financial')
@login_required
@admin_required
def financial_reports():
    """Financial reports and revenue analytics."""
    
    # Get completed service requests with amounts
    revenue_by_month = db.session.query(
        extract('year', ServiceRequest.updated_at).label('year'),
        extract('month', ServiceRequest.updated_at).label('month'),
        func.sum(ServiceRequest.total_amount).label('revenue'),
        func.count(ServiceRequest.request_id).label('completed_count')
    ).filter(
        ServiceRequest.status == 'completed',
        ServiceRequest.total_amount.isnot(None)
    ).group_by(
        extract('year', ServiceRequest.updated_at),
        extract('month', ServiceRequest.updated_at)
    ).order_by('year', 'month').all()
    
    # Revenue by category
    revenue_by_category = db.session.query(
        Category.category_name,
        func.sum(ServiceRequest.total_amount).label('revenue'),
        func.count(ServiceRequest.request_id).label('completed_count'),
        func.avg(ServiceRequest.total_amount).label('avg_amount')
    ).join(ServiceRequest).filter(
        ServiceRequest.status == 'completed',
        ServiceRequest.total_amount.isnot(None)
    ).group_by(Category.category_id).order_by('revenue desc').all()
    
    # Top earning vendors
    top_earning_vendors = db.session.query(
        VendorProfile.business_name,
        func.sum(ServiceRequest.total_amount).label('total_earnings'),
        func.count(ServiceRequest.request_id).label('completed_jobs'),
        func.avg(ServiceRequest.total_amount).label('avg_job_value')
    ).join(ServiceRequest).filter(
        ServiceRequest.status == 'completed',
        ServiceRequest.total_amount.isnot(None)
    ).group_by(VendorProfile.vendor_id).order_by('total_earnings desc').limit(15).all()
    
    return render_template('admin/financial_reports.html',
                         revenue_by_month=revenue_by_month,
                         revenue_by_category=revenue_by_category,
                         top_earning_vendors=top_earning_vendors)

@admin_bp.route('/reports/user-analytics')
@login_required
@admin_required
def user_analytics():
    """User behavior and engagement analytics."""
    
    # User activity metrics
    active_users_last_30_days = User.query.filter(
        User.last_login >= datetime.now() - timedelta(days=30),
        User.user_type == 'user'
    ).count()
    
    # Users by registration month
    users_by_month = db.session.query(
        extract('year', User.created_at).label('year'),
        extract('month', User.created_at).label('month'),
        func.count(User.id).label('count')
    ).filter(
        User.user_type == 'user'
    ).group_by(
        extract('year', User.created_at),
        extract('month', User.created_at)
    ).order_by('year', 'month').all()
    
    # User engagement (users with service requests)
    engaged_users = db.session.query(
        func.count(func.distinct(ServiceRequest.user_id)).label('engaged_users')
    ).scalar()
    
    total_users = User.query.filter_by(user_type='user').count()
    engagement_rate = (engaged_users / total_users * 100) if total_users > 0 else 0
    
    # Most active users
    most_active_users = db.session.query(
        User.username,
        User.email,
        func.count(ServiceRequest.request_id).label('total_requests')
    ).join(ServiceRequest).group_by(User.id).order_by('total_requests desc').limit(10).all()
    
    return render_template('admin/user_analytics.html',
                         active_users_last_30_days=active_users_last_30_days,
                         users_by_month=users_by_month,
                         engagement_rate=round(engagement_rate, 1),
                         most_active_users=most_active_users)

@admin_bp.route('/reports/export')
@login_required
@admin_required
def export_report():
    """Export comprehensive report to CSV."""
    
    import csv
    from io import StringIO
    
    report_type = request.args.get('type', 'overview')
    
    output = StringIO()
    writer = csv.writer(output)
    
    if report_type == 'overview':
        # Overview report
        writer.writerow(['Service Marketplace - Overview Report'])
        writer.writerow(['Generated on:', datetime.now().strftime('%Y-%m-%d %H:%M:%S')])
        writer.writerow([])
        
        # Statistics
        total_users = User.query.filter_by(user_type='user').count()
        total_vendors = VendorProfile.query.count()
        total_requests = ServiceRequest.query.count()
        completed_requests = ServiceRequest.query.filter_by(status='completed').count()
        
        writer.writerow(['Metric', 'Value'])
        writer.writerow(['Total Users', total_users])
        writer.writerow(['Total Vendors', total_vendors])
        writer.writerow(['Total Service Requests', total_requests])
        writer.writerow(['Completed Requests', completed_requests])
        writer.writerow(['Completion Rate %', round((completed_requests/total_requests*100) if total_requests > 0 else 0, 1)])
        
    elif report_type == 'vendors':
        # Vendor performance report
        writer.writerow(['Vendor Performance Report'])
        writer.writerow(['Generated on:', datetime.now().strftime('%Y-%m-%d %H:%M:%S')])
        writer.writerow([])
        writer.writerow(['Business Name', 'Rating', 'Total Reviews', 'Total Requests', 'Verified', 'Active'])
        
        vendors = VendorProfile.query.join(User).all()
        for vendor in vendors:
            total_requests = ServiceRequest.query.filter_by(vendor_id=vendor.vendor_id).count()
            writer.writerow([
                vendor.business_name or '',
                float(vendor.rating) if vendor.rating else 0.0,
                vendor.total_reviews,
                total_requests,
                'Yes' if vendor.is_verified else 'No',
                'Yes' if vendor.user.is_active else 'No'
            ])
    
    # Create response
    filename = f'{report_type}_report_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv'
    response = make_response(output.getvalue())
    response.headers['Content-Type'] = 'text/csv'
    response.headers['Content-Disposition'] = f'attachment; filename={filename}'
    
    return response

@admin_bp.route('/reports/api/chart-data')
@login_required
@admin_required
def chart_data():
    """API endpoint for chart data."""
    
    chart_type = request.args.get('type')
    days = int(request.args.get('days', 30))
    
    end_date = datetime.now()
    start_date = end_date - timedelta(days=days)
    
    if chart_type == 'registrations':
        data = db.session.query(
            func.date(User.created_at).label('date'),
            func.count(User.id).label('count')
        ).filter(
            User.created_at >= start_date,
            User.user_type == 'user'
        ).group_by(func.date(User.created_at)).order_by('date').all()
        
        return jsonify([{
            'date': item.date.strftime('%Y-%m-%d'),
            'count': item.count
        } for item in data])
    
    elif chart_type == 'requests':
        data = db.session.query(
            func.date(ServiceRequest.created_at).label('date'),
            func.count(ServiceRequest.request_id).label('count')
        ).filter(
            ServiceRequest.created_at >= start_date
        ).group_by(func.date(ServiceRequest.created_at)).order_by('date').all()
        
        return jsonify([{
            'date': item.date.strftime('%Y-%m-%d'),
            'count': item.count
        } for item in data])
    
    return jsonify({'error': 'Invalid chart type'})