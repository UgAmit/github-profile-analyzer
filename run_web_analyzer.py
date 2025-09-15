#!/usr/bin/env python3
"""
Web Interface Launcher for GitHub Profile Analyzer
"""

import subprocess
import sys
import os
import webbrowser
import time
import threading

def check_dependencies():
    """Check if required packages are installed"""
    try:
        import flask
        import flask_cors
        return True
    except ImportError:
        return False

def install_dependencies():
    """Install required dependencies"""
    print("📦 Installing web interface dependencies...")
    try:
        subprocess.run([sys.executable, '-m', 'pip', 'install', '-r', 'requirements_web.txt'], check=True)
        print("✅ Dependencies installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Error installing dependencies: {e}")
        return False

def open_browser():
    """Open browser after a delay"""
    time.sleep(3)
    webbrowser.open('http://localhost:5000')

def main():
    print("🚀 GitHub Profile Analyzer - Web Interface")
    print("=" * 50)
    
    # Check if config exists
    if not os.path.exists("config.json"):
        print("❌ Config file not found!")
        print("Please run the main GitHub Master Bot first to create config.json")
        return
    
    # Check dependencies
    if not check_dependencies():
        print("📦 Installing required dependencies...")
        if not install_dependencies():
            print("❌ Failed to install dependencies")
            return
    
    print("🌐 Starting web server...")
    print("📱 The web interface will open in your browser")
    print("🔗 URL: http://localhost:5000")
    print("⏹️  Press Ctrl+C to stop the server")
    print("=" * 50)
    
    # Open browser in a separate thread
    browser_thread = threading.Thread(target=open_browser)
    browser_thread.daemon = True
    browser_thread.start()
    
    try:
        # Start the Flask server
        subprocess.run([sys.executable, 'analyzer_api.py'], check=True)
    except KeyboardInterrupt:
        print("\n👋 Web server stopped")
    except subprocess.CalledProcessError as e:
        print(f"❌ Error running web server: {e}")

if __name__ == "__main__":
    main()
