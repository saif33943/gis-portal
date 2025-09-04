#!/usr/bin/env python3
"""
Test to verify polygon styling is correctly applied in HTML
"""

import requests

def test_styling_in_html():
    print("🎨 Verifying Polygon Styling in HTML...")
    
    try:
        # Get the HTML content
        response = requests.get("http://localhost:3000")
        
        if response.status_code == 200:
            html_content = response.text
            
            # Check for the styling code
            checks = [
                ("Gray boundary lines", "color: '#9ca3af'"),
                ("Green for Prive buitenruimte", "#4ade80"),
                ("Gray for Gebouw", "#6b7280"),
                ("Weight 1 for visible borders", "weight: 1"),
                ("Fill opacity settings", "fillOpacity = 0.4"),
                ("Pand type detection", "pandType.toLowerCase().includes('prive buitenruimte')"),
                ("Gebouw detection", "pandType.toLowerCase().includes('gebouw')")
            ]
            
            print("✅ HTML loaded successfully")
            print("\n🔍 Styling Checks:")
            
            all_passed = True
            for check_name, search_term in checks:
                if search_term in html_content:
                    print(f"  ✅ {check_name}")
                else:
                    print(f"  ❌ {check_name}")
                    all_passed = False
            
            if all_passed:
                print("\n🎉 All styling code is present!")
                print("\n🎯 To see the changes:")
                print("  1. Open http://localhost:3000 in a NEW browser tab/window")
                print("  2. Press Ctrl+F5 (or Cmd+Shift+R on Mac) to force refresh")
                print("  3. Login with admin/admin123")
                print("  4. Click '🗺️ Load All Real Data'")
                print("  5. Zoom in to level 14+")
                print("  6. Look for:")
                print("     • Green areas (#4ade80) = Prive buitenruimte")
                print("     • Gray areas (#6b7280) = Gebouw")
                print("     • Gray boundary lines (#9ca3af) = Subtle outlines")
            else:
                print("\n⚠️  Some styling code is missing")
                
        else:
            print(f"❌ Failed to load HTML: {response.status_code}")
            
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    test_styling_in_html()
