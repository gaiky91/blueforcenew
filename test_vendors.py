"""
Test script to verify vendor fix
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_vendor_status():
    try:
        from app import create_app, db
        from app.models.vendor import VendorProfile
        from app.models.user import User
        
        app = create_app()
        with app.app_context():
            # Get vendor counts
            total_vendors = VendorProfile.query.count()
            verified_vendors = VendorProfile.query.filter_by(is_verified=True).count()
            
            # Get vendors that will show in browse (active users + verified)
            browse_vendors = VendorProfile.query.join(
                User, VendorProfile.user_id == User.id
            ).filter(
                User.is_active == True,
                VendorProfile.is_verified == True
            ).count()
            
            print("=== VENDOR STATUS SUMMARY ===")
            print(f"Total vendors in database: {total_vendors}")
            print(f"Verified vendors: {verified_vendors}")
            print(f"Vendors visible in browse: {browse_vendors}")
            
            if browse_vendors > 0:
                print("✅ SUCCESS: Vendors should now be visible in browse page!")
                print("🔗 Visit: http://127.0.0.1:5000/user/browse")
            else:
                print("❌ ISSUE: No vendors will be visible in browse page")
                
                # Check individual vendor details
                vendors = VendorProfile.query.all()
                for vendor in vendors:
                    print(f"  - {vendor.business_name}: verified={vendor.is_verified}, user_active={vendor.user.is_active if vendor.user else False}")
            
            return browse_vendors > 0
            
    except Exception as e:
        print(f"Error: {e}")
        return False

if __name__ == "__main__":
    test_vendor_status()