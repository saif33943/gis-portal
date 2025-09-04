#!/usr/bin/env python3
"""
Quick sharing solution for GIS Portal
"""

import requests
import subprocess
import os

def check_gis_portal():
    """Check if GIS Portal is running"""
    try:
        response = requests.get('http://localhost:3000', timeout=5)
        if response.status_code == 200:
            print("✅ GIS Portal is running at http://localhost:3000")
            return True
        else:
            print("⚠️  GIS Portal might not be running properly")
            return False
    except:
        print("❌ GIS Portal is not running")
        print("Please start it first with: docker compose up -d")
        return False

def get_local_ip():
    """Get local IP address"""
    try:
        import socket
        hostname = socket.gethostname()
        local_ip = socket.gethostbyname(hostname)
        return local_ip
    except:
        return "192.168.100.217"  # Fallback to known IP

def create_sharing_instructions():
    """Create sharing instructions"""
    local_ip = get_local_ip()
    
    instructions = f"""
🚀 GIS Portal - Ready to Share!

## 📍 Current Status
✅ GIS Portal is running and fully functional
📍 Local Access: http://localhost:3000
📍 Local Network: http://{local_ip}:3000
🔑 Login: admin / admin123

## 🔗 Sharing Options

### Option 1: Local Network Sharing (Same WiFi)
If your friend is on the same WiFi/network:
- URL: http://{local_ip}:3000
- Login: admin / admin123
- Status: ✅ Ready to use

### Option 2: External Sharing (Manual ngrok)
Since ngrok was just installed, you need to:

1. **Restart your terminal/PowerShell** (to update PATH)
2. **Run ngrok manually**:
   ```
   ngrok http 3000
   ```
3. **Share the generated URL** with your friend

### Option 3: Alternative External Sharing
If ngrok doesn't work, try:
1. **localtunnel**: `npx localtunnel --port 3000`
2. **serveo**: `ssh -R 80:localhost:3000 serveo.net`
3. **Cloudflare Tunnel**: Install cloudflared and run tunnel

## 🎯 Features to Show Your Friend

### Address-Based NLP Search
Try these search queries:
- "Oevergriend" (street name)
- "1356EC" (postal code)  
- "Almere" (city)
- "Complex 1120+1272" (neighborhood)
- "Bouwblok 1120" (building block)

### Map Features
- Smart zoom (markers when zoomed out, shapes when zoomed in)
- Color-coded shapes (green gardens, gray buildings)
- Clustering of points
- Directional search ("north-east private buitenruimte")

### User Interface
- Apple-like clean design
- Full-screen map
- Responsive layout

## 📋 Quick Commands

# Check if everything is running
docker compose ps

# Test locally
curl http://localhost:3000
curl http://localhost:8000/health

# Start ngrok (after restarting terminal)
ngrok http 3000

## 🎉 Ready to Share!

Your GIS Portal with address-based NLP search is fully functional and ready for review!
"""
    
    print(instructions)
    
    # Save instructions to file
    with open("SHARING_INSTRUCTIONS.txt", "w") as f:
        f.write(instructions)
    
    print("✅ Instructions saved to SHARING_INSTRUCTIONS.txt")

def main():
    print("🚀 Quick Sharing Setup for GIS Portal...")
    
    # Check if GIS Portal is running
    if check_gis_portal():
        create_sharing_instructions()
        
        print("\n📋 Next Steps:")
        print("1. Restart your terminal/PowerShell")
        print("2. Run: ngrok http 3000")
        print("3. Share the generated URL with your friend")
        print("4. Send them the SHARING_INSTRUCTIONS.txt file")
        
        print("\n🎯 For immediate sharing:")
        print(f"   If your friend is on the same WiFi: http://{get_local_ip()}:3000")
        print("   Login: admin / admin123")
    else:
        print("\n❌ Please start the GIS Portal first:")
        print("   docker compose up -d")

if __name__ == "__main__":
    main()
