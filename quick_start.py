#!/usr/bin/env python3
"""
Quick Start Script for Email Automation Application
"""

import os
import sys
import subprocess
import webbrowser
from pathlib import Path

def print_header():
    """Print application header"""
    print("=" * 60)
    print("🚀 Email Automation Application - Quick Start")
    print("=" * 60)
    print()

def check_python_version():
    """Check Python version"""
    print("🐍 Checking Python version...")
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print("❌ Python 3.8 or higher is required")
        print(f"   Current version: {version.major}.{version.minor}.{version.micro}")
        return False
    else:
        print(f"✅ Python {version.major}.{version.minor}.{version.micro} - OK")
        return True

def install_dependencies():
    """Install Python dependencies"""
    print("\n📦 Installing dependencies...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✅ Dependencies installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install dependencies: {e}")
        return False

def setup_environment():
    """Set up environment file"""
    print("\n🔧 Setting up environment...")
    
    env_file = Path(".env")
    if env_file.exists():
        print("✅ .env file already exists")
        return True
    
    # Create .env file from template
    try:
        with open("env_example.txt", "r") as f:
            template = f.read()
        
        with open(".env", "w") as f:
            f.write(template)
        
        print("✅ Created .env file from template")
        print("   Please edit .env file with your API keys")
        return True
    except Exception as e:
        print(f"❌ Failed to create .env file: {e}")
        return False

def open_setup_links():
    """Open setup links in browser"""
    print("\n🌐 Opening setup links...")
    
    links = {
        "Groq Console": "https://console.groq.com/",
        "Google Cloud Console": "https://console.cloud.google.com/",
        "Gmail API Setup Guide": "https://developers.google.com/gmail/api/quickstart/python"
    }
    
    for name, url in links.items():
        print(f"   Opening {name}...")
        try:
            webbrowser.open(url)
        except Exception as e:
            print(f"   ❌ Failed to open {name}: {e}")

def show_next_steps():
    """Show next steps for setup"""
    print("\n" + "=" * 60)
    print("📋 NEXT STEPS")
    print("=" * 60)
    print()
    print("1. 🔑 Get your Groq API key:")
    print("   - Visit https://console.groq.com/")
    print("   - Sign up and create an API key")
    print("   - Add it to your .env file")
    print()
    print("2. 📧 Set up Gmail API:")
    print("   - Go to https://console.cloud.google.com/")
    print("   - Create a new project")
    print("   - Enable Gmail API")
    print("   - Create OAuth 2.0 credentials")
    print("   - Download as 'credentials.json'")
    print()
    print("3. 📝 Configure your .env file:")
    print("   - Add your Groq API key")
    print("   - Add your Gmail address")
    print()
    print("4. 🧪 Test your setup:")
    print("   python test_setup.py")
    print()
    print("5. 🚀 Run the application:")
    print("   # Command line:")
    print("   python main.py your_file.xlsx --dry-run")
    print()
    print("   # GUI:")
    print("   python gui_app.py")
    print()

def main():
    """Main quick start function"""
    print_header()
    
    # Check Python version
    if not check_python_version():
        print("\n❌ Please upgrade Python and try again")
        return False
    
    # Install dependencies
    if not install_dependencies():
        print("\n❌ Failed to install dependencies")
        return False
    
    # Setup environment
    if not setup_environment():
        print("\n❌ Failed to setup environment")
        return False
    
    # Open setup links
    open_setup_links()
    
    # Show next steps
    show_next_steps()
    
    print("🎉 Quick start completed!")
    print("   Follow the steps above to complete your setup.")
    
    return True

if __name__ == "__main__":
    try:
        success = main()
        if not success:
            sys.exit(1)
    except KeyboardInterrupt:
        print("\n\n⚠️  Setup interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        sys.exit(1) 