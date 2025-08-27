#!/usr/bin/env python3
"""
Script to fix vendor verification status and check database state
"""

from app import create_app, db
from app.models.vendor import VendorProfile
from app.models.user import User
from app.utils.seed import seed_database

def check_and_fix_vendors():
    """Check current vendor status and fix verification if needed."""
    
    app = create_app()
    
    with app.app_context():
        # Check current vendors
        vendors = VendorProfile.query.all()
        print(f"Total vendors in database: {len(vendors)}")
        
        if len(vendors) == 0:
            print("No vendors found. Running seeding...")
            seed_database()
            vendors = VendorProfile.query.all()
            print(f"After seeding - Total vendors: {len(vendors)}")
        
        # Check verification status
        verified_count = 0
        unverified_vendors = []
        
        for vendor in vendors:
            print(f"Vendor: {vendor.business_name or 'Unnamed'}")
            print(f"  - ID: {vendor.vendor_id}")
            print(f"  - User active: {vendor.user.is_active if vendor.user else 'No user'}")
            print(f"  - Is verified: {vendor.is_verified}")
            
            if vendor.is_verified:
                verified_count += 1
            else:
                unverified_vendors.append(vendor)
        
        print(f"\nVerified vendors: {verified_count}")
        print(f"Unverified vendors: {len(unverified_vendors)}")
        
        # Fix unverified vendors
        if unverified_vendors:
            print("\nUpdating unverified vendors...")
            for vendor in unverified_vendors:
                vendor.is_verified = True
                print(f"  - Updated {vendor.business_name or 'Vendor ID ' + str(vendor.vendor_id)} to verified")
            
            db.session.commit()
            print("All vendors updated to verified status!")
        
        # Final check
        print("\nFinal verification check:")
        verified_vendors = VendorProfile.query.join(
            User, VendorProfile.user_id == User.id
        ).filter(
            User.is_active == True,
            VendorProfile.is_verified == True
        ).all()
        
        print(f"Vendors that will show in browse: {len(verified_vendors)}")
        for vendor in verified_vendors:
            print(f"  - {vendor.business_name}")

if __name__ == "__main__":
    check_and_fix_vendors()