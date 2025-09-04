#!/usr/bin/env python3
"""
GIS Portal Presentation Video Creator
This script helps create a professional presentation video for the GIS Portal project.
"""

import os
import time
import requests
from datetime import datetime

def capture_screenshots():
    """Capture screenshots for the presentation video"""
    print("📸 Capturing screenshots for GIS Portal presentation...")
    
    # Ensure screenshots directory exists
    screenshots_dir = "presentation_screenshots"
    if not os.path.exists(screenshots_dir):
        os.makedirs(screenshots_dir)
    
    # Login to get token
    print("🔐 Logging in to capture screenshots...")
    login_response = requests.post("http://localhost:8000/login", 
                                 json={"username": "admin", "password": "admin123"})
    
    if login_response.status_code != 200:
        print("❌ Failed to login")
        return
    
    token = login_response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    print("✅ Login successful")
    
    # List of screenshots to capture
    screenshots = [
        {
            "name": "01_opening_interface",
            "description": "Main interface with search bar",
            "url": "http://localhost:8000",
            "note": "Capture the main interface with the search bar visible"
        },
        {
            "name": "02_problem_search",
            "description": "Search showing 244 results (problem)",
            "url": "http://localhost:8000",
            "note": "Search for 'jaagmeent 173' showing 244 results"
        },
        {
            "name": "03_solution_search",
            "description": "Search showing 1 result (solution)",
            "url": "http://localhost:8000",
            "note": "Search for 'jaagmeent 173' showing 1 result"
        },
        {
            "name": "04_map_view",
            "description": "Map with clustering and markers",
            "url": "http://localhost:8000",
            "note": "Map view with data loaded and clustering visible"
        },
        {
            "name": "05_search_types",
            "description": "Different search types demonstration",
            "url": "http://localhost:8000",
            "note": "Show different search types (exact address, directional, neighborhood)"
        },
        {
            "name": "06_login_interface",
            "description": "User authentication interface",
            "url": "http://localhost:8000",
            "note": "Login modal or user interface"
        },
        {
            "name": "07_responsive_design",
            "description": "Responsive design on different screen sizes",
            "url": "http://localhost:8000",
            "note": "Show interface on different screen sizes"
        }
    ]
    
    print(f"\n📋 Screenshots to capture:")
    for i, screenshot in enumerate(screenshots, 1):
        print(f"   {i}. {screenshot['name']} - {screenshot['description']}")
        print(f"      Note: {screenshot['note']}")
    
    print(f"\n🎯 Instructions:")
    print(f"1. Open your browser and navigate to http://localhost:8000")
    print(f"2. Login with admin/admin123")
    print(f"3. Capture each screenshot manually using browser dev tools or screenshot tool")
    print(f"4. Save screenshots in the '{screenshots_dir}' directory")
    print(f"5. Use the naming convention shown above")
    
    return screenshots

def create_video_script():
    """Create a detailed video script"""
    print("\n📝 Creating detailed video script...")
    
    script = """
# GIS Portal Presentation Video Script (40 seconds)

## Scene 1: Opening (0-5 seconds)
**Visual:** Animated logo with "GIS Portal - Dutch Spatial Data Management"
**Voiceover:** "Introducing GIS Portal - the next generation of spatial data management for Dutch municipalities."

## Scene 2: Problem Statement (5-12 seconds)
**Visual:** Show search interface with 244 results for "jaagmeent 173"
**Voiceover:** "Traditional GIS systems often return hundreds of irrelevant results, making it difficult for users to find exactly what they're looking for."

## Scene 3: Solution Demo (12-25 seconds)
**Visual:** Same search returning 1 result, map with single marker
**Voiceover:** "Our intelligent search system automatically detects search types and returns precise results. Whether you're searching for exact addresses, directions, or neighborhoods, you get exactly what you need."

## Scene 4: Key Features (25-35 seconds)
**Visual:** Split screen showing smart search, cache clearing, map clustering, authentication
**Voiceover:** "Featuring smart search routing, automatic cache management, real-time data visualization, and secure user authentication - all in a modern, responsive interface."

## Scene 5: Call to Action (35-40 seconds)
**Visual:** Contact information and project title
**Voiceover:** "Transform your spatial data management today. Contact us to learn more about GIS Portal."

## Technical Requirements:
- Resolution: 1920x1080 (Full HD)
- Format: MP4
- Duration: 40 seconds
- Audio: Professional voiceover with background music
- Visual Style: Dark theme with green accent (#00c853)
"""
    
    with open("video_script.txt", "w") as f:
        f.write(script)
    
    print("✅ Video script saved as 'video_script.txt'")
    return script

def generate_presentation_assets():
    """Generate presentation assets and instructions"""
    print("\n🎨 Generating presentation assets...")
    
    # Create assets directory
    assets_dir = "presentation_assets"
    if not os.path.exists(assets_dir):
        os.makedirs(assets_dir)
    
    # Create logo SVG
    logo_svg = f'''<svg width="400" height="200" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="bg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" style="stop-color:#0b0b0c;stop-opacity:1" />
      <stop offset="100%" style="stop-color:#043019;stop-opacity:1" />
    </linearGradient>
  </defs>
  <rect width="400" height="200" fill="url(#bg)"/>
  <circle cx="50" cy="100" r="8" fill="#00c853" filter="drop-shadow(0 0 10px #00c853)"/>
  <text x="80" y="90" font-family="Inter, sans-serif" font-size="32" font-weight="bold" fill="#f5f5f7">GIS Portal</text>
  <text x="80" y="120" font-family="Inter, sans-serif" font-size="16" fill="#a1a1aa">Dutch Spatial Data Management</text>
</svg>'''
    
    with open(f"{assets_dir}/logo.svg", "w") as f:
        f.write(logo_svg)
    
    # Create color palette
    colors_css = f'''
/* GIS Portal Color Palette */
:root {{
  --bg: #0b0b0c;
  --panel: #111214;
  --muted: #a1a1aa;
  --text: #f5f5f7;
  --accent: #00c853;
  --glass: rgba(255,255,255,0.06);
  --border: rgba(255,255,255,0.08);
  --error: #ef4444;
  --success: #10b981;
}}
'''
    
    with open(f"{assets_dir}/colors.css", "w") as f:
        f.write(colors_css)
    
    # Create presentation instructions
    instructions = f'''
# GIS Portal Presentation Video Creation Instructions

## Required Software:
1. **Screen Recording:** OBS Studio, Camtasia, or similar
2. **Video Editing:** Adobe Premiere Pro, DaVinci Resolve, or similar
3. **Audio Recording:** Audacity or professional recording software
4. **Graphics:** Adobe Illustrator, Figma, or similar

## Steps to Create the Video:

### 1. Prepare Screenshots
- Capture all screenshots listed in the script
- Ensure high quality (1920x1080 resolution)
- Use consistent lighting and positioning

### 2. Record Voiceover
- Use professional microphone
- Speak clearly and at moderate pace
- Record in quiet environment
- Save as high-quality audio file

### 3. Create Video
- Import screenshots and logo
- Add smooth transitions (fade, slide)
- Sync voiceover with visuals
- Add subtle background music
- Include captions if needed

### 4. Export
- Format: MP4
- Resolution: 1920x1080
- Duration: 40 seconds
- Quality: High (for professional presentation)

## Key Visual Elements:
- Dark theme with green accent (#00c853)
- Inter font family
- Smooth animations
- Professional transitions
- Clear call-to-action

## Contact Information to Include:
- Project: GIS Portal
- Contact: [Your contact details]
- Website: [Your website]
- Email: [Your email]
'''
    
    with open(f"{assets_dir}/instructions.md", "w") as f:
        f.write(instructions)
    
    print(f"✅ Presentation assets created in '{assets_dir}' directory")
    print(f"   - logo.svg (animated logo)")
    print(f"   - colors.css (color palette)")
    print(f"   - instructions.md (detailed instructions)")

def main():
    """Main function to create presentation materials"""
    print("🎬 GIS Portal Presentation Video Creator")
    print("=" * 50)
    
    # Check if server is running
    try:
        response = requests.get("http://localhost:8000", timeout=5)
        if response.status_code != 200:
            print("⚠️  Server might not be running. Please start the server first.")
    except:
        print("⚠️  Cannot connect to server. Please ensure the server is running on localhost:8000")
    
    # Create presentation materials
    screenshots = capture_screenshots()
    script = create_video_script()
    generate_presentation_assets()
    
    print(f"\n🎉 Presentation materials created successfully!")
    print(f"\n📁 Files created:")
    print(f"   - video_script.txt (detailed script)")
    print(f"   - presentation_screenshots/ (directory for screenshots)")
    print(f"   - presentation_assets/ (logos, colors, instructions)")
    
    print(f"\n🚀 Next steps:")
    print(f"1. Capture screenshots using the provided list")
    print(f"2. Record professional voiceover")
    print(f"3. Create video using video editing software")
    print(f"4. Export as MP4 for presentation")
    
    print(f"\n💡 Tips for professional video:")
    print(f"   - Use consistent branding colors")
    print(f"   - Add smooth transitions")
    print(f"   - Include background music")
    print(f"   - Test on different devices")
    print(f"   - Keep file size reasonable for sharing")

if __name__ == "__main__":
    main()
