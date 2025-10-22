#!/usr/bin/env python
"""
Verification script for AI Business Analyst installation
"""

import os
import sys

def check_file_exists(filepath, description):
    """Check if a file exists"""
    exists = os.path.exists(filepath)
    status = "✅" if exists else "❌"
    print(f"{status} {description}: {filepath}")
    return exists

def verify_installation():
    """Verify the AI Business Analyst installation"""
    
    print("=" * 70)
    print("🔍 AI Business Analyst Installation Verification")
    print("=" * 70)
    
    all_checks = []
    
    # Check Django app structure
    print("\n📁 Checking Django App Structure...")
    checks = [
        ('/workspace/business_ai/__init__.py', 'App init file'),
        ('/workspace/business_ai/models.py', 'Models file'),
        ('/workspace/business_ai/views.py', 'Views file'),
        ('/workspace/business_ai/ai_service.py', 'AI service file'),
        ('/workspace/business_ai/urls.py', 'URLs file'),
        ('/workspace/business_ai/admin.py', 'Admin file'),
    ]
    for filepath, desc in checks:
        all_checks.append(check_file_exists(filepath, desc))
    
    # Check templates
    print("\n🎨 Checking Templates...")
    checks = [
        ('/workspace/business_ai/templates/business_ai/ai_report.html', 'Main dashboard template'),
        ('/workspace/business_ai/templates/business_ai/report_history.html', 'History template'),
    ]
    for filepath, desc in checks:
        all_checks.append(check_file_exists(filepath, desc))
    
    # Check migrations
    print("\n🗄️ Checking Migrations...")
    checks = [
        ('/workspace/business_ai/migrations/__init__.py', 'Migrations init'),
        ('/workspace/business_ai/migrations/0001_initial.py', 'Initial migration'),
    ]
    for filepath, desc in checks:
        all_checks.append(check_file_exists(filepath, desc))
    
    # Check documentation
    print("\n📚 Checking Documentation...")
    checks = [
        ('/workspace/README.md', 'Main README'),
        ('/workspace/business_ai/README.md', 'Module README'),
        ('/workspace/SETUP_GUIDE.md', 'Setup guide'),
        ('/workspace/AI_BUSINESS_ANALYST_SUMMARY.md', 'Implementation summary'),
        ('/workspace/.env.example', 'Environment template'),
    ]
    for filepath, desc in checks:
        all_checks.append(check_file_exists(filepath, desc))
    
    # Check integration
    print("\n🔗 Checking Integration...")
    
    # Check settings.py
    settings_path = '/workspace/travel/settings.py'
    if os.path.exists(settings_path):
        with open(settings_path, 'r') as f:
            settings_content = f.read()
            has_business_ai = "'business_ai'" in settings_content or '"business_ai"' in settings_content
            status = "✅" if has_business_ai else "❌"
            print(f"{status} business_ai in INSTALLED_APPS")
            all_checks.append(has_business_ai)
    
    # Check URLs
    urls_path = '/workspace/travel/urls.py'
    if os.path.exists(urls_path):
        with open(urls_path, 'r') as f:
            urls_content = f.read()
            has_ai_urls = 'business_ai' in urls_content
            status = "✅" if has_ai_urls else "❌"
            print(f"{status} business_ai URLs configured")
            all_checks.append(has_ai_urls)
    
    # Check database
    print("\n💾 Checking Database...")
    db_path = '/workspace/db.sqlite3'
    db_exists = os.path.exists(db_path)
    status = "✅" if db_exists else "❌"
    print(f"{status} Database file exists")
    all_checks.append(db_exists)
    
    # Check sample data script
    print("\n🎲 Checking Sample Data...")
    script_path = '/workspace/populate_sample_data.py'
    script_exists = os.path.exists(script_path)
    status = "✅" if script_exists else "❌"
    print(f"{status} Sample data script available")
    all_checks.append(script_exists)
    
    # Summary
    print("\n" + "=" * 70)
    total_checks = len(all_checks)
    passed_checks = sum(all_checks)
    percentage = (passed_checks / total_checks * 100) if total_checks > 0 else 0
    
    print(f"📊 Verification Results: {passed_checks}/{total_checks} checks passed ({percentage:.1f}%)")
    
    if percentage == 100:
        print("\n🎉 SUCCESS! AI Business Analyst is fully installed and ready!")
        print("\n🚀 Next Steps:")
        print("   1. Start server: python3 manage.py runserver")
        print("   2. Visit: http://localhost:8000/ai-analyst/")
        print("   3. Login with: sample_vendor / password123")
        print("\n📖 Documentation:")
        print("   - Setup Guide: /workspace/SETUP_GUIDE.md")
        print("   - Module Docs: /workspace/business_ai/README.md")
        print("   - Summary: /workspace/AI_BUSINESS_ANALYST_SUMMARY.md")
    else:
        print("\n⚠️ Some checks failed. Please review the errors above.")
        return 1
    
    print("=" * 70)
    return 0

if __name__ == '__main__':
    try:
        exit_code = verify_installation()
        sys.exit(exit_code)
    except Exception as e:
        print(f"\n❌ Error during verification: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
