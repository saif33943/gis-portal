#!/usr/bin/env python3
"""
Setup ngrok authentication and start tunnel
"""

import subprocess
import os
import sys

def find_ngrok():
    """Find ngrok executable"""
    possible_paths = [
        "ngrok",
        r"C:\Users\Admin\AppData\Local\Microsoft\WinGet\Packages\Ngrok.Ngrok_Microsoft.Winget.Source_8wekyb3d8bbwe\ngrok.exe",
        r"C:\Program Files\ngrok\ngrok.exe",
        r"C:\ngrok\ngrok.exe"
    ]
    
    for path in possible_paths:
        try:
            if path == "ngrok":
                result = subprocess.run([path, "version"], capture_output=True, text=True)
            else:
                result = subprocess.run([path, "version"], capture_output=True, text=True)
            if result.returncode == 0:
                return path
        except:
            continue
    
    return None

def setup_ngrok_auth():
    """Setup ngrok authentication"""
    ngrok_path = find_ngrok()
    
    if not ngrok_path:
        print("❌ ngrok not found!")
        print("Please install ngrok manually:")
        print("1. Go to: https://ngrok.com/download")
        print("2. Download and extract to C:\\ngrok")
        print("3. Add C:\\ngrok to your PATH")
        return False
    
    print(f"✅ Found ngrok at: {ngrok_path}")
    
    # Get auth token from user
    print("\n🔑 To get your ngrok auth token:")
    print("1. Go to: https://dashboard.ngrok.com/get-started/your-authtoken")
    print("2. Sign up/Login (free)")
    print("3. Copy your authtoken")
    
    token = input("\nEnter your ngrok authtoken: ").strip()
    
    if not token or token == "YOUR_TOKEN_HERE":
        print("❌ Please enter a valid authtoken")
        return False
    
    # Set the authtoken
    try:
        if ngrok_path == "ngrok":
            subprocess.run([ngrok_path, "authtoken", token], check=True)
        else:
            subprocess.run([ngrok_path, "authtoken", token], check=True)
        print("✅ Authtoken set successfully!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to set authtoken: {e}")
        return False

def start_ngrok_tunnel():
    """Start ngrok tunnel"""
    ngrok_path = find_ngrok()
    
    if not ngrok_path:
        print("❌ ngrok not found!")
        return False
    
    print(f"\n🚀 Starting ngrok tunnel...")
    print(f"Using: {ngrok_path}")
    
    try:
        # Start ngrok tunnel
        if ngrok_path == "ngrok":
            process = subprocess.Popen([ngrok_path, "http", "3000"])
        else:
            process = subprocess.Popen([ngrok_path, "http", "3000"])
        
        print("✅ ngrok tunnel started!")
        print("\n📋 Next steps:")
        print("1. Check http://localhost:4040 for the tunnel status")
        print("2. Copy the public URL (https://xxx.ngrok.io)")
        print("3. Share that URL with your friend")
        print("4. Login: admin / admin123")
        
        print("\n⚠️  Keep this terminal open to maintain the tunnel")
        print("Press Ctrl+C to stop")
        
        # Keep the process running
        process.wait()
        
    except KeyboardInterrupt:
        print("\n🛑 Stopping tunnel...")
        process.terminate()
        print("✅ Tunnel stopped")
    except Exception as e:
        print(f"❌ Failed to start tunnel: {e}")
        return False

def main():
    print("🚀 ngrok Setup and Tunnel Starter")
    print("=" * 40)
    
    # Setup authentication
    if setup_ngrok_auth():
        # Start tunnel
        start_ngrok_tunnel()
    else:
        print("\n❌ Setup failed. Please try again.")

if __name__ == "__main__":
    main()
