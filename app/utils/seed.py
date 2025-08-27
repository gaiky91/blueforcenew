"""
Database seeding utility for initial data setup
"""

from app import db
from app.models.user import User
from app.models.category import Category
from app.models.vendor import VendorProfile, VendorCategory
from app.models.employee import Employee
from app.models.service_request import ServiceRequest
from datetime import datetime, date, time

def seed_database():
    """Seed the database with initial data."""
    
    print("Seeding database...")
    
    # Create categories
    categories_data = [
        {'name': 'Plumbing', 'description': 'Plumbing services including repairs, installations, and maintenance'},
        {'name': 'Electrical', 'description': 'Electrical services including wiring, repairs, and installations'},
        {'name': 'Cleaning', 'description': 'Professional cleaning services for homes and offices'},
        {'name': 'Carpentry', 'description': 'Carpentry and woodworking services'},
        {'name': 'Painting', 'description': 'Interior and exterior painting services'},
        {'name': 'Gardening', 'description': 'Landscaping and garden maintenance services'},
        {'name': 'Computer Repair', 'description': 'Computer and technology repair services'},
        {'name': 'Appliance Repair', 'description': 'Home appliance repair and maintenance'},
        {'name': 'Moving', 'description': 'Moving and relocation services'},
        {'name': 'Tutoring', 'description': 'Educational tutoring and training services'}
    ]
    
    categories = []
    for cat_data in categories_data:
        category = Category.query.filter_by(category_name=cat_data['name']).first()
        if not category:
            category = Category(
                category_name=cat_data['name'],
                description=cat_data['description']
            )
            db.session.add(category)
            categories.append(category)
        else:
            categories.append(category)
    
    db.session.commit()
    print(f"Created {len(categories_data)} categories")
    
    # Create admin user
    admin = User.query.filter_by(username='admin').first()
    if not admin:
        admin = User(
            username='admin',
            email='admin@serviceplatform.com',
            password='AdminPassword123!',
            user_type='admin',
            phone='(555) 000-0001'
        )
        db.session.add(admin)
        db.session.commit()
        print("Created admin user")
    
    # Create sample users
    users_data = [
        {'username': 'john_doe', 'email': 'john@example.com', 'phone': '(555) 123-4567'},
        {'username': 'jane_smith', 'email': 'jane@example.com', 'phone': '(555) 234-5678'},
        {'username': 'mike_johnson', 'email': 'mike@example.com', 'phone': '(555) 345-6789'},
        {'username': 'sarah_wilson', 'email': 'sarah@example.com', 'phone': '(555) 456-7890'},
        {'username': 'david_brown', 'email': 'david@example.com', 'phone': '(555) 567-8901'}
    ]
    
    sample_users = []
    for user_data in users_data:
        user = User.query.filter_by(username=user_data['username']).first()
        if not user:
            user = User(
                username=user_data['username'],
                email=user_data['email'],
                password='UserPassword123!',
                user_type='user',
                phone=user_data['phone']
            )
            db.session.add(user)
            sample_users.append(user)
        else:
            sample_users.append(user)
    
    db.session.commit()
    print(f"Created {len(users_data)} sample users")
    
    # Create sample vendors
    vendors_data = [
        {
            'username': 'bob_plumber',
            'email': 'bob@bobplumbing.com',
            'phone': '(555) 111-2222',
            'business_name': 'Bob\'s Plumbing Services',
            'business_description': 'Professional plumbing services with 15 years of experience',
            'business_address': '123 Main St, Anytown, State 12345',
            'primary_category': 'Plumbing'
        },
        {
            'username': 'alice_electric',
            'email': 'alice@aliceelectric.com',
            'phone': '(555) 222-3333',
            'business_name': 'Alice\'s Electrical Solutions',
            'business_description': 'Licensed electrician providing residential and commercial services',
            'business_address': '456 Oak Ave, Anytown, State 12345',
            'primary_category': 'Electrical'
        },
        {
            'username': 'clean_team',
            'email': 'info@cleanteam.com',
            'phone': '(555) 333-4444',
            'business_name': 'Clean Team Services',
            'business_description': 'Professional cleaning services for homes and offices',
            'business_address': '789 Pine Rd, Anytown, State 12345',
            'primary_category': 'Cleaning'
        },
        {
            'username': 'tom_carpenter',
            'email': 'tom@tomscarpentry.com',
            'phone': '(555) 444-5555',
            'business_name': 'Tom\'s Custom Carpentry',
            'business_description': 'Custom carpentry and woodworking services',
            'business_address': '321 Elm St, Anytown, State 12345',
            'primary_category': 'Carpentry'
        },
        {
            'username': 'paint_pro',
            'email': 'info@paintpro.com',
            'phone': '(555) 555-6666',
            'business_name': 'Paint Pro Services',
            'business_description': 'Professional painting services for interior and exterior',
            'business_address': '654 Maple Dr, Anytown, State 12345',
            'primary_category': 'Painting'
        }
    ]
    
    sample_vendors = []
    for vendor_data in vendors_data:
        user = User.query.filter_by(username=vendor_data['username']).first()
        if not user:
            # Create vendor user
            user = User(
                username=vendor_data['username'],
                email=vendor_data['email'],
                password='VendorPassword123!',
                user_type='vendor',
                phone=vendor_data['phone']
            )
            db.session.add(user)
            db.session.flush()  # Get user ID
            
            # Get primary category
            primary_category = Category.query.filter_by(
                category_name=vendor_data['primary_category']
            ).first()
            
            # Create vendor profile
            vendor_profile = VendorProfile(
                user_id=user.id,
                business_name=vendor_data['business_name'],
                business_description=vendor_data['business_description'],
                business_address=vendor_data['business_address'],
                primary_category_id=primary_category.category_id if primary_category else None
            )
            vendor_profile.is_verified = True  # Set vendors as verified so they show in browse
            db.session.add(vendor_profile)
            sample_vendors.append(vendor_profile)
    
    db.session.commit()
    print(f"Created {len(vendors_data)} sample vendors")
    
    # Add vendor categories (many-to-many relationships)
    for vendor_profile in sample_vendors:
        if vendor_profile.primary_category_id:
            vendor_category = VendorCategory(
                vendor_id=vendor_profile.vendor_id,
                category_id=vendor_profile.primary_category_id
            )
            db.session.add(vendor_category)
            
            # Add some additional categories for variety
            if vendor_profile.business_name == 'Bob\'s Plumbing Services':
                # Add appliance repair category
                appliance_cat = Category.query.filter_by(category_name='Appliance Repair').first()
                if appliance_cat:
                    vendor_category2 = VendorCategory(
                        vendor_id=vendor_profile.vendor_id,
                        category_id=appliance_cat.category_id
                    )
                    db.session.add(vendor_category2)
    
    db.session.commit()
    print("Added vendor-category relationships")
    
    # Create sample employees
    for vendor_profile in sample_vendors[:3]:  # Only for first 3 vendors
        employees_data = [
            {'name': f'Employee 1 - {vendor_profile.business_name}', 'phone': '(555) 777-8888'},
            {'name': f'Employee 2 - {vendor_profile.business_name}', 'phone': '(555) 888-9999'}
        ]
        
        for emp_data in employees_data:
            employee = Employee(
                emp_name=emp_data['name'],
                vendor_id=vendor_profile.vendor_id,
                category_id=vendor_profile.primary_category_id,
                phone=emp_data['phone']
            )
            db.session.add(employee)
    
    db.session.commit()
    print("Created sample employees")
    
    # Create sample service requests
    if sample_users and sample_vendors:
        requests_data = [
            {
                'user': sample_users[0],
                'vendor': sample_vendors[0],
                'description': 'Need kitchen sink repair, it\'s leaking badly',
                'status': 'completed',
                'rating': 5
            },
            {
                'user': sample_users[1],
                'vendor': sample_vendors[1],
                'description': 'Install new ceiling fan in living room',
                'status': 'in_progress',
                'rating': None
            },
            {
                'user': sample_users[2],
                'vendor': sample_vendors[2],
                'description': 'Deep cleaning for 3 bedroom apartment',
                'status': 'initiated',
                'rating': None
            },
            {
                'user': sample_users[0],
                'vendor': sample_vendors[3],
                'description': 'Build custom bookshelf for home office',
                'status': 'accepted',
                'rating': None
            },
            {
                'user': sample_users[3],
                'vendor': sample_vendors[0],
                'description': 'Bathroom plumbing inspection and minor repairs',
                'status': 'completed',
                'rating': 4
            }
        ]
        
        for req_data in requests_data:
            service_request = ServiceRequest(
                user_id=req_data['user'].id,
                vendor_id=req_data['vendor'].vendor_id,
                service_description=req_data['description'],
                category_id=req_data['vendor'].primary_category_id,
                status=req_data['status']
            )
            
            if req_data['rating']:
                service_request.rating = req_data['rating']
                service_request.review_text = f"Great service! Rating: {req_data['rating']} stars"
                
                # Update vendor rating
                req_data['vendor'].update_rating(req_data['rating'])
            
            db.session.add(service_request)
    
    db.session.commit()
    print("Created sample service requests")
    
    print("Database seeding completed successfully!")

def clear_database():
    """Clear all data from the database."""
    print("Clearing database...")
    
    # Delete in reverse order of dependencies
    ServiceRequest.query.delete()
    Employee.query.delete()
    VendorCategory.query.delete()
    VendorProfile.query.delete()
    Category.query.delete()
    User.query.delete()
    
    db.session.commit()
    print("Database cleared!")