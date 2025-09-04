#!/usr/bin/env python3
"""
Download and install the latest ngrok version
"""

import requests
import zipfile
import os
import shutil
import subprocess
import sys

def download_ngrok():
    """Download the latest ngrok version"""
    print("📥 Downloading latest ngrok...")
    
    # Download URL for Windows
    url = "https://bin.equinox.io/c/bNyj1mQVY4c/ngrok-v3-stable-windows-amd64.zip"
    
    try:
        response = requests.get(url, stream=True)
        response.raise_for_status()
        
        # Save to file
        with open("ngrok.zip", "wb") as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)
        
        print("✅ Download completed!")
        return True
        
    except Exception as e:
        print(f"❌ Download failed: {e}")
        return False

def install_ngrok():
    """Install ngrok"""
    print("📦 Installing ngrok...")
    
    try:
        # Create ngrok directory
        ngrok_dir = "C:\\ngrok"
        os.makedirs(ngrok_dir, exist_ok=True)
        
        # Extract zip file
        with zipfile.ZipFile("ngrok.zip", 'r') as zip_ref:
            zip_ref.extractall(ngrok_dir)
        
        # Clean up zip file
        os.remove("ngrok.zip")
        
        print(f"✅ ngrok installed to: {ngrok_dir}")
        return True
        
    except Exception as e:
        print(f"❌ Installation failed: {e}")
        return False

def add_to_path():
    """Add ngrok to PATH"""
    print("🔧 Adding ngrok to PATH...")
    
    try:
        # Get current PATH
        current_path = os.environ.get('PATH', '')
        ngrok_path = "C:\\ngrok"
        
        if ngrok_path not in current_path:
            # Add to PATH for current session
            os.environ['PATH'] = current_path + ";" + ngrok_path
            
            print("✅ Added to PATH for current session")
            print("⚠️  For permanent PATH, you'll need to restart your terminal")
        else:
            print("✅ Already in PATH")
        
        return True
        
    except Exception as e:
        print(f"❌ Failed to add to PATH: {e}")
        return False

def test_ngrok():
    """Test ngrok installation"""
    print("🧪 Testing ngrok...")
    
    try:
        # Try to run ngrok version
        result = subprocess.run(["C:\\ngrok\\ngrok.exe", "version"], 
                              capture_output=True, text=True)
        
        if result.returncode == 0:
            print(f"✅ ngrok working: {result.stdout.strip()}")
            return True
        else:
            print(f"❌ ngrok test failed: {result.stderr}")
            return False
            
    except Exception as e:
        print(f"❌ Test failed: {e}")
        return False

def main():
    print("🚀 ngrok Updater")
    print("=" * 30)
    
    # Download
    if not download_ngrok():
        return
    
    # Install
    if not install_ngrok():
        return
    
    # Add to PATH
    if not add_to_path():
        return
    
    # Test
    if not test_ngrok():
        return
    
    print("\n🎉 ngrok updated successfully!")
    print("\n📋 Next steps:")
    print("1. Restart your terminal to ensure PATH is updated")
    print("2. Run: ngrok authtoken YOUR_TOKEN")
    print("3. Run: ngrok http 3000")
    print("4. Share the public URL with your friend")

if __name__ == "__main__":
    main()
