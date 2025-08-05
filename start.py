#!/usr/bin/env python3
import subprocess
import sys
import os

def install_requirements():
    """Install required packages"""
    subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])

def create_directories():
    """Create necessary directories"""
    os.makedirs("data/documents", exist_ok=True)
    os.makedirs("data/vector_store", exist_ok=True)

def main():
    print("Setting up LLM Document Processing System...")
    
    # Create directories
    create_directories()
    print("✓ Created data directories")
    
    # Install requirements
    print("Installing requirements...")
    install_requirements()
    print("✓ Requirements installed")
    
    print("\nSetup complete!")
    print("\nNext steps:")
    print("1. Create .env file with your API keys")
    print("2. Run: uvicorn app.main:app --reload")
    print("3. Visit: http://localhost:8000/docs")

if __name__ == "__main__":
    main() 