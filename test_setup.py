#!/usr/bin/env python3
"""
Test script to verify setup and configuration
"""

import os
import sys
from dotenv import load_dotenv

def test_environment():
    """Test environment variables"""
    print("🔧 Testing Environment Variables...")
    
    load_dotenv()
    
    required_vars = {
        'GROQ_API_KEY': 'Groq API Key',
        'SENDER_EMAIL': 'Sender Email'
    }
    
    missing_vars = []
    for var, description in required_vars.items():
        value = os.getenv(var)
        if value:
            print(f"✓ {description}: {'*' * len(value)} (hidden)")
        else:
            print(f"✗ {description}: Not found")
            missing_vars.append(var)
    
    return len(missing_vars) == 0

def test_files():
    """Test required files"""
    print("\n📁 Testing Required Files...")
    
    required_files = [
        ('requirements.txt', 'Dependencies file'),
        ('config.py', 'Configuration file'),
        ('main.py', 'Main application'),
        ('excel_processor.py', 'Excel processor'),
        ('company_researcher.py', 'Company researcher'),
        ('email_sender.py', 'Email sender')
    ]
    
    missing_files = []
    for filename, description in required_files:
        if os.path.exists(filename):
            print(f"✓ {description}: {filename}")
        else:
            print(f"✗ {description}: {filename} (missing)")
            missing_files.append(filename)
    
    return len(missing_files) == 0

def test_gmail_credentials():
    """Test Gmail credentials file"""
    print("\n📧 Testing Gmail Credentials...")
    
    credentials_file = os.getenv('GMAIL_CREDENTIALS_FILE', 'credentials.json')
    
    if os.path.exists(credentials_file):
        print(f"✓ Gmail credentials: {credentials_file}")
        return True
    else:
        print(f"✗ Gmail credentials: {credentials_file} (missing)")
        print("  → Download from Google Cloud Console")
        return False

def test_dependencies():
    """Test Python dependencies"""
    print("\n📦 Testing Dependencies...")
    
    required_packages = [
        'pandas',
        'openpyxl', 
        'groq',
        'google.auth',
        'google_auth_oauthlib',
        'googleapiclient',
        'python-dotenv'
    ]
    
    missing_packages = []
    for package in required_packages:
        try:
            __import__(package.replace('-', '_'))
            print(f"✓ {package}")
        except ImportError:
            print(f"✗ {package} (not installed)")
            missing_packages.append(package)
    
    return len(missing_packages) == 0

def test_groq_connection():
    """Test Groq API connection"""
    print("\n🤖 Testing Groq API Connection...")
    
    try:
        import groq
        from config import Config
        
        if not Config.GROQ_API_KEY:
            print("✗ Groq API key not found in environment")
            return False
        
        client = groq.Groq(api_key=Config.GROQ_API_KEY)
        
        # Test with a simple request
        response = client.chat.completions.create(
            model=Config.GROQ_MODEL,
            messages=[
                {"role": "user", "content": "Hello, this is a test."}
            ],
            max_tokens=10
        )
        
        print("✓ Groq API connection successful")
        return True
        
    except Exception as e:
        print(f"✗ Groq API connection failed: {e}")
        return False

def main():
    """Run all tests"""
    print("🧪 Email Automation Setup Test")
    print("=" * 40)
    
    tests = [
        ("Environment Variables", test_environment),
        ("Required Files", test_files),
        ("Gmail Credentials", test_gmail_credentials),
        ("Python Dependencies", test_dependencies),
        ("Groq API Connection", test_groq_connection)
    ]
    
    results = []
    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"✗ {test_name}: Error - {e}")
            results.append((test_name, False))
    
    # Summary
    print("\n" + "=" * 40)
    print("📊 TEST SUMMARY")
    print("=" * 40)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{status} {test_name}")
    
    print(f"\nOverall: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n🎉 All tests passed! Your setup is ready.")
        print("You can now run: python main.py data/companies/Companies.xlsx --dry-run")
    else:
        print("\n⚠️  Some tests failed. Please fix the issues above before proceeding.")
        print("Check the README.md for detailed setup instructions.")
    
    return passed == total

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1) 