#!/usr/bin/env python3
"""
Start sharing GIS Portal with ngrok
"""

import subprocess
import requests
import time
import json

def start_ngrok_tunnel():
    """Start ngrok tunnel and get public URL"""
    print("Starting ngrok tunnel...")
    
    try:
        # Start ngrok in background
        process = subprocess.Popen(
            ['ngrok', 'http', '3000'],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        
        print("Waiting for ngrok to start...")
        time.sleep(5)
        
        # Get the public URL
        try:
            response = requests.get('http://localhost:4040/api/tunnels', timeout=10)
            if response.status_code == 200:
                tunnels = response.json()['tunnels']
                for tunnel in tunnels:
                    if tunnel['proto'] == 'https':
                        public_url = tunnel['public_url']
                        print(f"✅ Public URL: {public_url}")
                        return public_url, process
        except Exception as e:
            print(f"Could not get tunnel info: {e}")
        
        print("⚠️  ngrok started but couldn't get public URL")
        print("Check http://localhost:4040 for the tunnel status")
        return None, process
        
    except Exception as e:
        print(f"❌ Failed to start ngrok: {e}")
        return None, None

def main():
    print("🚀 Starting GIS Portal Sharing...")
    
    # Check if GIS Portal is running
    try:
        response = requests.get('http://localhost:3000', timeout=5)
        if response.status_code == 200:
            print("✅ GIS Portal is running")
        else:
            print("⚠️  GIS Portal might not be running properly")
    except:
        print("❌ GIS Portal is not running")
        print("Please start it first with: docker compose up -d")
        return
    
    # Start ngrok tunnel
    public_url, process = start_ngrok_tunnel()
    
    if public_url:
        print(f"\n🎉 SUCCESS! Your GIS Portal is now accessible at:")
        print(f"   {public_url}")
        print(f"\n📋 Share this information with your friend:")
        print(f"   URL: {public_url}")
        print(f"   Login: admin / admin123")
        print(f"\n🔧 Test queries for your friend:")
        print(f"   - Oevergriend")
        print(f"   - 1356EC")
        print(f"   - Almere")
        print(f"   - Complex 1120+1272")
        print(f"   - Bouwblok 1120")
        print(f"\n⚠️  Keep this terminal open to maintain the tunnel")
        print(f"   Press Ctrl+C to stop sharing")
        
        try:
            # Keep the process running
            process.wait()
        except KeyboardInterrupt:
            print("\n🛑 Stopping tunnel...")
            process.terminate()
            print("✅ Tunnel stopped")
    else:
        print("❌ Failed to create shareable link")
        print("Please check if ngrok is properly configured")

if __name__ == "__main__":
    main()
