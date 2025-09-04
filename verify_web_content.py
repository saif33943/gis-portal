#!/usr/bin/env python3
"""
Verify web interface content has authentication features
"""

import requests

def verify_web_content():
    print("🔍 Verifying Web Interface Content")
    print("=" * 50)
    
    try:
        response = requests.get("http://localhost:3000", timeout=5)
        content = response.text
        
        # Check for authentication features
        checks = [
            ("Login button", "showLoginModal()"),
            ("Login modal", "loginModal"),
            ("Authentication", "authToken"),
            ("User interface", "updateUserInterface()"),
            ("PAND data", "loadPandData()"),
            ("VBO data", "loadVboData()"),
            ("Dutch spatial", "Dutch Spatial Data Management"),
            ("Almere", "GIS Portal for Almere")
        ]
        
        all_passed = True
        for feature, search_term in checks:
            if search_term in content:
                print(f"✅ {feature}: Found")
            else:
                print(f"❌ {feature}: Missing")
                all_passed = False
        
        print(f"\n📊 Content size: {len(content)} characters")
        
        if all_passed:
            print("\n🎉 All authentication features are present!")
            print("\n🌐 Open http://localhost:3000 in your browser")
            print("🔑 You should now see a 'Login' button in the top right")
            print("💡 Try logging in with: admin/admin123")
        else:
            print("\n⚠️  Some features are missing. The interface may not be fully updated.")
            
    except Exception as e:
        print(f"❌ Error checking web content: {e}")

if __name__ == "__main__":
    verify_web_content()
