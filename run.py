"""
Main application entry point
"""

import os
from flask.cli import with_appcontext
from app import create_app, db

# Load environment variables
from dotenv import load_dotenv
load_dotenv()

app = create_app(os.getenv('FLASK_ENV', 'development'))

@app.cli.command()
@with_appcontext
def create_db():
    """Create the database if it doesn't exist."""
    try:
        import psycopg2
        from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT
        
        # Get database URL from config
        db_url = app.config['SQLALCHEMY_DATABASE_URI']
        if not db_url or not db_url.startswith('postgresql://'):
            print("❌ Invalid PostgreSQL database URL")
            return
        
        # Parse database URL
        url_parts = db_url.replace('postgresql://', '').split('@')
        auth_parts = url_parts[0].split(':')
        host_parts = url_parts[1].split('/')
        
        username = auth_parts[0]
        password = auth_parts[1]
        host_port = host_parts[0].split(':')
        host = host_port[0]
        port = host_port[1] if len(host_port) > 1 else '5432'
        database = host_parts[1] if len(host_parts) > 1 else 'postgres'
        
        print(f"🔍 Checking database '{database}' on {host}:{port}")
        
        # Connect to default postgres database to create our database
        conn = psycopg2.connect(
            host=host,
            port=port,
            database='postgres',  # Connect to default database
            user=username,
            password=password
        )
        conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
        
        cursor = conn.cursor()
        
        # Check if database exists
        cursor.execute(
            "SELECT 1 FROM pg_catalog.pg_database WHERE datname = %s",
            (database,)
        )
        exists = cursor.fetchone()
        
        if exists:
            print(f"✅ Database '{database}' already exists")
        else:
            # Create the database
            cursor.execute(f'CREATE DATABASE "{database}"')
            print(f"✅ Database '{database}' created successfully")
        
        cursor.close()
        conn.close()
        print("🎉 Database creation completed!")
        
    except ImportError:
        print("❌ psycopg2 not installed. Install with: pip install psycopg2-binary")
    except Exception as e:
        print(f"❌ Database creation failed: {str(e)}")

@app.cli.command()
@with_appcontext
def init_db():
    """Initialize the database tables."""
    db.create_all()
    print("Database tables initialized!")

@app.cli.command()
@with_appcontext
def seed_db():
    """Seed the database with initial data."""
    from app.utils.seed import seed_database
    seed_database()
    print("Database seeded!")

@app.cli.command()
@with_appcontext
def fix_vendors():
    """Fix vendor verification status."""
    from app.models.vendor import VendorProfile
    
    # Update all vendors to be verified
    updated = VendorProfile.query.filter_by(is_verified=False).update({'is_verified': True})
    db.session.commit()
    
    total_vendors = VendorProfile.query.count()
    verified_vendors = VendorProfile.query.filter_by(is_verified=True).count()
    
    print(f"Updated {updated} vendors to verified status")
    print(f"Total vendors: {total_vendors}")
    print(f"Verified vendors: {verified_vendors}")

@app.cli.command()
@with_appcontext
def setup_db():
    """Complete database setup: create database, initialize tables, and seed data."""
    from app.utils.seed import seed_database
    
    print("🚀 Starting complete database setup...")
    
    # Step 1: Create database (call the create_db function logic)
    try:
        import psycopg2
        from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT
        
        db_url = app.config['SQLALCHEMY_DATABASE_URI']
        if db_url and db_url.startswith('postgresql://'):
            url_parts = db_url.replace('postgresql://', '').split('@')
            auth_parts = url_parts[0].split(':')
            host_parts = url_parts[1].split('/')
            
            username = auth_parts[0]
            password = auth_parts[1]
            host_port = host_parts[0].split(':')
            host = host_port[0]
            port = host_port[1] if len(host_port) > 1 else '5432'
            database = host_parts[1] if len(host_parts) > 1 else 'postgres'
            
            conn = psycopg2.connect(
                host=host, port=port, database='postgres',
                user=username, password=password
            )
            conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
            cursor = conn.cursor()
            
            cursor.execute(
                "SELECT 1 FROM pg_catalog.pg_database WHERE datname = %s",
                (database,)
            )
            exists = cursor.fetchone()
            
            if not exists:
                cursor.execute(f'CREATE DATABASE "{database}"')
                print(f"✅ Database '{database}' created")
            else:
                print(f"✅ Database '{database}' exists")
            
            cursor.close()
            conn.close()
    except Exception as e:
        print(f"⚠️ Database creation step failed: {str(e)}")
    
    # Step 2: Create tables
    try:
        db.create_all()
        print("✅ Database tables created")
    except Exception as e:
        print(f"❌ Table creation failed: {str(e)}")
        return
    
    # Step 3: Seed initial data
    try:
        seed_database()
        print("✅ Database seeded with initial data")
    except Exception as e:
        print(f"⚠️ Seeding failed: {str(e)}")
    
    print("🎉 Database setup completed!")

@app.cli.command()
@with_appcontext
def reset_db():
    """Reset the database (drop all tables and recreate)."""
    if input("Are you sure you want to reset the database? (y/N): ").lower() == 'y':
        db.drop_all()
        db.create_all()
        from app.utils.seed import seed_database
        seed_database()
        print("Database reset and seeded!")
    else:
        print("Database reset cancelled.")

@app.shell_context_processor
def make_shell_context():
    """Make database and models available in shell context."""
    from app.models.user import User
    from app.models.vendor import VendorProfile, VendorCategory
    from app.models.category import Category
    from app.models.employee import Employee
    from app.models.service_request import ServiceRequest
    
    return {
        'db': db,
        'User': User,
        'VendorProfile': VendorProfile,
        'VendorCategory': VendorCategory,
        'Category': Category,
        'Employee': Employee,
        'ServiceRequest': ServiceRequest
    }

if __name__ == '__main__':
    # Check if we need to setup the database first
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == 'setup':
        with app.app_context():
            # Run the setup_db command
            from flask.cli import with_appcontext
            setup_db()
    else:
        app.run(debug=True, host='0.0.0.0', port=5000)