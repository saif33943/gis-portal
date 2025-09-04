#!/usr/bin/env python3
"""
Setup external sharing for GIS Portal using ngrok
"""

import subprocess
import requests
import time
import os
import sys

def check_ngrok_installed():
    """Check if ngrok is installed"""
    try:
        result = subprocess.run(['ngrok', 'version'], capture_output=True, text=True)
        return result.returncode == 0
    except FileNotFoundError:
        return False

def install_ngrok():
    """Install ngrok using winget or chocolatey"""
    print("Installing ngrok...")
    
    # Try winget first (Windows)
    try:
        subprocess.run(['winget', 'install', 'ngrok.ngrok'], check=True)
        print("✅ ngrok installed via winget")
        return True
    except subprocess.CalledProcessError:
        pass
    
    # Try chocolatey
    try:
        subprocess.run(['choco', 'install', 'ngrok'], check=True)
        print("✅ ngrok installed via chocolatey")
        return True
    except subprocess.CalledProcessError:
        pass
    
    print("❌ Could not install ngrok automatically")
    print("Please install manually from: https://ngrok.com/download")
    return False

def create_ngrok_config():
    """Create ngrok configuration"""
    config_dir = os.path.expanduser("~/.ngrok2")
    os.makedirs(config_dir, exist_ok=True)
    
    config_content = """version: "2"
authtoken: YOUR_AUTH_TOKEN_HERE
tunnels:
  gis-portal:
    addr: 3000
    proto: http
    subdomain: gis-portal-demo
"""
    
    config_file = os.path.join(config_dir, "ngrok.yml")
    with open(config_file, "w") as f:
        f.write(config_content)
    
    print(f"✅ Created ngrok config at: {config_file}")
    print("⚠️  Please add your ngrok auth token to the config file")

def start_ngrok_tunnel():
    """Start ngrok tunnel"""
    print("Starting ngrok tunnel...")
    
    try:
        # Start ngrok in background
        process = subprocess.Popen(
            ['ngrok', 'http', '3000'],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        
        # Wait a moment for ngrok to start
        time.sleep(3)
        
        # Get the public URL
        try:
            response = requests.get('http://localhost:4040/api/tunnels')
            if response.status_code == 200:
                tunnels = response.json()['tunnels']
                for tunnel in tunnels:
                    if tunnel['proto'] == 'https':
                        public_url = tunnel['public_url']
                        print(f"✅ Public URL: {public_url}")
                        return public_url, process
        except:
            pass
        
        print("⚠️  ngrok started but couldn't get public URL")
        print("Check http://localhost:4040 for the tunnel status")
        return None, process
        
    except Exception as e:
        print(f"❌ Failed to start ngrok: {e}")
        return None, None

def create_shareable_document():
    """Create a shareable document with instructions"""
    doc_content = """# GIS Portal - Shareable Link

## Access Information
- **URL**: [Will be provided by ngrok]
- **Login**: admin / admin123

## Features to Test

### 1. Address-Based Search
Try these search queries:
- `Oevergriend` (street name)
- `1356EC` (postal code)
- `Almere` (city)
- `Complex 1120+1272` (neighborhood)
- `Bouwblok 1120` (building block)

### 2. Map Features
- **Smart Zoom**: Zoom out to see markers, zoom in to see detailed shapes
- **Clustering**: Points cluster together when zoomed out
- **Layer Management**: Different data layers (PAND, VHE, Complex, Bouwblok)
- **Directional Search**: Try "north-east private buitenruimte"

### 3. Visual Features
- **Apple-like Design**: Clean, modern interface
- **Full-screen Map**: Map takes up most of the screen
- **Color-coded Shapes**: 
  - Green: Private buitenruimte (private gardens)
  - Gray: Gebouw (buildings)
  - Gray borders: Building boundaries

## Technical Details
- **Backend**: FastAPI with PostgreSQL/PostGIS
- **Frontend**: HTML/CSS/JavaScript with Leaflet.js
- **Data**: Real Almere, Netherlands GIS data
- **Search**: NLP-based address and spatial search

## Feedback Areas
1. **User Experience**: How intuitive is the interface?
2. **Search Functionality**: How well does the address search work?
3. **Map Interaction**: How responsive is the map?
4. **Visual Design**: How appealing is the design?
5. **Performance**: How fast does it load and respond?

## Known Issues
- Some postal codes may not return results (data limitations)
- Complex queries might need refinement
- Mobile responsiveness could be improved

## Contact
For technical questions or feedback, please contact the developer.
"""
    
    with open("SHAREABLE_GUIDE.md", "w") as f:
        f.write(doc_content)
    
    print("✅ Created shareable guide: SHAREABLE_GUIDE.md")

def main():
    print("🚀 Setting up External Sharing for GIS Portal...")
    
    # Check if ngrok is installed
    if not check_ngrok_installed():
        print("ngrok not found. Installing...")
        if not install_ngrok():
            print("\n📋 Manual Installation Required:")
            print("1. Download ngrok from: https://ngrok.com/download")
            print("2. Extract to a folder in your PATH")
            print("3. Sign up for free account at: https://ngrok.com")
            print("4. Get your auth token and run: ngrok authtoken YOUR_TOKEN")
            return
    
    # Create ngrok config
    create_ngrok_config()
    
    # Create shareable document
    create_shareable_document()
    
    print("\n✅ External sharing setup completed!")
    print("\n📋 Next Steps:")
    print("1. Get ngrok auth token from: https://dashboard.ngrok.com/get-started/your-authtoken")
    print("2. Run: ngrok authtoken YOUR_TOKEN")
    print("3. Start tunnel: ngrok http 3000")
    print("4. Share the public URL with your friend")
    print("5. Send them the SHAREABLE_GUIDE.md file")
    
    print("\n🔗 Quick Start:")
    print("Run this command to start sharing:")
    print("ngrok http 3000")

if __name__ == "__main__":
    main()
