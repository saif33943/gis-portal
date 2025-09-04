#!/usr/bin/env python3
"""
Test script to verify smart zoom functionality
"""

import requests
import json

def test_smart_zoom():
    print("🧪 Testing Smart Zoom Functionality")
    print("=" * 50)
    
    # Test web interface
    print("🌐 Testing web interface...")
    try:
        response = requests.get("http://localhost:3000", timeout=10)
        if response.status_code == 200:
            print("   ✅ Web interface is accessible")
            
            # Check for smart zoom elements
            content = response.text
            
            # Check for smart zoom CSS and JS
            if "ZOOM_THRESHOLDS" in content:
                print("   ✅ Smart zoom thresholds detected")
            else:
                print("   ❌ Smart zoom thresholds not found")
            
            if "updateLayerVisibility" in content:
                print("   ✅ Smart layer management detected")
            else:
                print("   ❌ Smart layer management not found")
            
            if "zoomIndicator" in content:
                print("   ✅ Zoom indicator detected")
            else:
                print("   ❌ Zoom indicator not found")
            
            if "markerLayer" in content and "polygonLayer" in content:
                print("   ✅ Multiple layer types detected")
            else:
                print("   ❌ Multiple layer types not found")
                
        else:
            print(f"   ❌ Web interface returned status {response.status_code}")
            
    except Exception as e:
        print(f"   ❌ Error accessing web interface: {e}")
    
    print("\n🎯 Smart Zoom Features:")
    print("📊 Zoom Levels:")
    print("   - Zoom < 12: 🔍 'Zoom in to see data'")
    print("   - Zoom 12-13: 📍 'Showing markers' (simplified)")
    print("   - Zoom 14-15: 🏗️ 'Showing building shapes' (polygons)")
    print("   - Zoom 16+: 🏠 'Showing detailed points' (full detail)")
    
    print("\n🎮 How to Test:")
    print("1. Open http://localhost:3000")
    print("2. Login with admin/admin123")
    print("3. Load some data (Real PAND or Real VHE)")
    print("4. Zoom out to see markers only")
    print("5. Zoom in gradually to see shapes appear")
    print("6. Look for the zoom indicator in top-right")
    
    print("\n✨ Smart Features:")
    print("   - 🔄 Automatic layer switching based on zoom")
    print("   - 📍 Simplified markers when zoomed out")
    print("   - 🏗️ Detailed polygons when zoomed in")
    print("   - 🏠 Individual points at highest zoom")
    print("   - 💡 Visual zoom indicator")
    print("   - ⚡ Smooth transitions between zoom levels")

if __name__ == "__main__":
    test_smart_zoom()
