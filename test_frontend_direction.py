#!/usr/bin/env python3
"""
Test frontend direction search functionality
"""

import requests

def test_frontend_direction_search():
    print("🌐 Testing Frontend Direction Search...")
    print("=" * 50)
    
    # Test if frontend is accessible
    try:
        response = requests.get("http://localhost:3000")
        if response.status_code == 200:
            print("✅ Frontend is accessible")
            
            # Check if direction search functionality is present
            html_content = response.text
            
            # Check for direction search features
            checks = [
                ("Direction search placeholder", "north-east private buitenruimte"),
                ("Direction keywords detection", "directionKeywords"),
                ("Direction search API endpoint", "/api/direction-search"),
                ("Direction result display", "props.direction"),
                ("Compass emoji", "🧭")
            ]
            
            print("\n🔍 Frontend Features Check:")
            for check_name, search_term in checks:
                if search_term in html_content:
                    print(f"  ✅ {check_name}")
                else:
                    print(f"  ❌ {check_name}")
                    
        else:
            print(f"❌ Frontend not accessible: {response.status_code}")
            
    except Exception as e:
        print(f"❌ Error accessing frontend: {e}")
    
    print("\n🎯 How to Test Direction Search:")
    print("=" * 50)
    print("1. Open http://localhost:3000 in your browser")
    print("2. Login with admin/admin123")
    print("3. Click '🗺️ Load All Real Data' to load the data")
    print("4. Try these direction search queries:")
    print("   • 'north-east private buitenruimte'")
    print("   • 'southwest prive buitenruimte'")
    print("   • 'noord-oost prive'")
    print("   • 'zuidwest buitenruimte'")
    print("   • 'north gebouw'")
    print("   • 'east private outdoor space'")
    print("\n5. Look for results with:")
    print("   • 🧭 compass emoji")
    print("   • Direction pills (North, Northeast, etc.)")
    print("   • Distance information")
    print("   • Nearest building references")
    
    print("\n✨ Expected Behavior:")
    print("=" * 50)
    print("• Direction searches should return private outdoor spaces")
    print("• Results should show the orientation relative to buildings")
    print("• Each result should display direction, distance, and nearest building")
    print("• Regular searches should still work for non-directional queries")
    print("• The map should show the results with proper styling")

if __name__ == "__main__":
    test_frontend_direction_search()
