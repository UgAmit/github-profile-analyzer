#!/usr/bin/env python3
"""
Quick runner for GitHub Profile Analyzer
"""

import subprocess
import sys
import os

def main():
    print("🚀 Starting GitHub Profile Analyzer...")
    print("="*50)
    
    # Check if config exists
    if not os.path.exists("config.json"):
        print("❌ Config file not found!")
        print("Please run the main GitHub Master Bot first to create config.json")
        return
    
    # Run the profile analyzer
    try:
        subprocess.run([sys.executable, "github_profile_analyzer.py"], check=True)
    except subprocess.CalledProcessError as e:
        print(f"❌ Error running analyzer: {e}")
    except KeyboardInterrupt:
        print("\n👋 Goodbye!")

if __name__ == "__main__":
    main()
