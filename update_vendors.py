#!/usr/bin/env python3
"""
Quick script to set all existing vendors as verified
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import create_app, db
from app.models.vendor import VendorProfile

def update_vendors():
    app = create_app()
    with app.app_context():
        # Update all vendors to be verified
        updated = VendorProfile.query.filter_by(is_verified=False).update({'is_verified': True})
        db.session.commit()
        
        total_vendors = VendorProfile.query.count()
        verified_vendors = VendorProfile.query.filter_by(is_verified=True).count()
        
        print(f"Updated {updated} vendors to verified status")
        print(f"Total vendors: {total_vendors}")
        print(f"Verified vendors: {verified_vendors}")

if __name__ == "__main__":
    update_vendors()