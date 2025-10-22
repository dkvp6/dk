#!/usr/bin/env python
"""
Script to populate sample booking data for testing the AI Business Analyst
"""

import os
import django
from datetime import datetime, timedelta
import random

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'travel.settings')
django.setup()

from trip.models import Package, Booking, User

def create_sample_data():
    """Create sample packages and bookings for testing"""
    
    print("🚀 Starting sample data creation...")
    
    # Get or create a vendor user
    vendor, created = User.objects.get_or_create(
        username='sample_vendor',
        defaults={
            'email': 'vendor@example.com',
            'is_staff': False
        }
    )
    if created:
        vendor.set_password('password123')
        vendor.save()
        print("✓ Created sample vendor user")
    else:
        print("✓ Using existing vendor user")
    
    # Sample package data
    package_data = [
        {
            'name': 'Goa Beach Paradise',
            'desc': 'Enjoy the sun, sand, and sea at beautiful Goa beaches',
            'price': 12000,
            'destination': 'Goa',
            'is_top': True,
            'is_approved': True
        },
        {
            'name': 'Kerala Backwaters Tour',
            'desc': 'Experience the serene backwaters of Kerala',
            'price': 15000,
            'destination': 'Kerala',
            'is_top': True,
            'is_approved': True
        },
        {
            'name': 'Rajasthan Heritage Tour',
            'desc': 'Explore the royal heritage of Rajasthan',
            'price': 18000,
            'destination': 'Rajasthan',
            'is_top': False,
            'is_approved': True
        },
        {
            'name': 'Himachal Hill Station',
            'desc': 'Relax in the beautiful mountains of Himachal',
            'price': 10000,
            'destination': 'Himachal',
            'is_top': False,
            'is_approved': True
        },
        {
            'name': 'Andaman Island Getaway',
            'desc': 'Discover the pristine beaches of Andaman',
            'price': 25000,
            'destination': 'Andaman',
            'is_top': True,
            'is_approved': True
        },
        {
            'name': 'Manali Adventure',
            'desc': 'Adventure sports and mountain views',
            'price': 8000,
            'destination': 'Himachal',
            'is_top': False,
            'is_approved': True
        }
    ]
    
    # Create packages
    packages = []
    for pkg_data in package_data:
        pkg, created = Package.objects.get_or_create(
            name=pkg_data['name'],
            vendor=vendor,
            defaults=pkg_data
        )
        packages.append(pkg)
        if created:
            print(f"✓ Created package: {pkg.name}")
    
    # Create sample bookings over the last 30 days
    today = datetime.now().date()
    booking_count = 0
    
    # Different booking patterns for different packages
    booking_patterns = {
        0: 15,  # Goa - very popular
        1: 12,  # Kerala - popular
        2: 8,   # Rajasthan - moderate
        3: 10,  # Himachal - moderate
        4: 5,   # Andaman - less popular (expensive)
        5: 3,   # Manali - low bookings
    }
    
    sample_names = [
        'Rahul Sharma', 'Priya Patel', 'Amit Kumar', 'Sneha Singh',
        'Vikram Reddy', 'Ananya Gupta', 'Rohan Verma', 'Kavya Nair',
        'Arjun Mehta', 'Diya Joshi', 'Karan Malhotra', 'Riya Kapoor'
    ]
    
    sample_phones = [
        '9876543210', '9123456780', '9988776655', '9876012345',
        '9801234567', '9456123789', '9345678901', '9234567890'
    ]
    
    for pkg_idx, package in enumerate(packages):
        num_bookings = booking_patterns.get(pkg_idx, 5)
        
        for _ in range(num_bookings):
            # Random date in last 30 days
            days_ago = random.randint(1, 30)
            booking_date = today - timedelta(days=days_ago)
            
            # Random customer
            customer_name = random.choice(sample_names)
            customer_phone = random.choice(sample_phones)
            
            # Create booking
            booking, created = Booking.objects.get_or_create(
                package=package,
                booking_date=booking_date,
                cus_name=customer_name,
                cus_ph=customer_phone,
                defaults={
                    'booked_on': booking_date
                }
            )
            
            if created:
                booking_count += 1
    
    print(f"\n✅ Sample data creation complete!")
    print(f"📦 Packages created: {len(packages)}")
    print(f"📅 Bookings created: {booking_count}")
    print(f"💰 Total revenue: ₹{sum([pkg.price * booking_patterns.get(i, 0) for i, pkg in enumerate(packages)]):,}")
    print("\n🎯 You can now access the AI Business Analyst dashboard!")
    print("   Login and navigate to: /ai-analyst/")

if __name__ == '__main__':
    try:
        create_sample_data()
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
