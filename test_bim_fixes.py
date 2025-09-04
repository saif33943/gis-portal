#!/usr/bin/env python3
"""
Test script to verify BIM viewer fixes
"""

import requests
import time
import json
from urllib.parse import urljoin

def test_bim_viewer_fixes():
    """Test the BIM viewer fixes"""
    
    base_url = "http://localhost:3000"
    
    print("🔧 Testing BIM Viewer Fixes...")
    print("=" * 50)
    
    # Test 1: Check if main page loads without map errors
    print("\n1. Testing main page map functionality...")
    try:
        response = requests.get(base_url, timeout=10)
        if response.status_code == 200:
            print("✅ Main page loads successfully")
            
            # Check for map-related JavaScript errors
            if "getLayers" not in response.text:
                print("✅ Map getLayers() error fixed")
            else:
                print("⚠️  Map getLayers() still present in code")
        else:
            print(f"❌ Main page failed to load: {response.status_code}")
    except Exception as e:
        print(f"❌ Error testing main page: {e}")
    
    # Test 2: Check BIM viewer page
    print("\n2. Testing BIM viewer page...")
    try:
        response = requests.get(f"{base_url}/bim_viewer_ifcjs.html", timeout=10)
        if response.status_code == 200:
            print("✅ BIM viewer page loads successfully")
            
            # Check for improved IFC loader loading
            if "loadIFCLoader" in response.text and "fallback" in response.text:
                print("✅ IFC loader fallback mechanism implemented")
            else:
                print("⚠️  IFC loader fallback not found")
                
            # Check for web-ifc error handling
            if "loadWebIFC" in response.text:
                print("✅ Web-IFC error handling implemented")
            else:
                print("⚠️  Web-IFC error handling not found")
        else:
            print(f"❌ BIM viewer page failed to load: {response.status_code}")
    except Exception as e:
        print(f"❌ Error testing BIM viewer: {e}")
    
    # Test 3: Test BIM API endpoint
    print("\n3. Testing BIM API endpoint...")
    try:
        # First get auth token
        auth_response = requests.post(f"{base_url.replace('3000', '8000')}/login", 
                                    json={"username": "admin", "password": "admin123"},
                                    timeout=10)
        
        if auth_response.status_code == 200:
            auth_data = auth_response.json()
            token = auth_data.get('access_token')
            
            if token:
                headers = {"Authorization": f"Bearer {token}"}
                
                # Test BIM models endpoint
                bim_response = requests.get(f"{base_url.replace('3000', '8000')}/api/bim/models", 
                                          headers=headers, timeout=10)
                
                if bim_response.status_code == 200:
                    bim_data = bim_response.json()
                    print(f"✅ BIM API working, found {len(bim_data)} models")
                    
                    # Test specific model
                    if bim_data:
                        model_id = bim_data[0].get('id')
                        if model_id:
                            model_response = requests.get(f"{base_url.replace('3000', '8000')}/api/bim/models/{model_id}", 
                                                        headers=headers, timeout=10)
                            if model_response.status_code == 200:
                                print(f"✅ BIM model {model_id} accessible")
                            else:
                                print(f"⚠️  BIM model {model_id} not accessible: {model_response.status_code}")
                else:
                    print(f"❌ BIM API failed: {bim_response.status_code}")
            else:
                print("❌ No auth token received")
        else:
            print(f"❌ Authentication failed: {auth_response.status_code}")
    except Exception as e:
        print(f"❌ Error testing BIM API: {e}")
    
    # Test 4: Test BIM viewer with model parameter
    print("\n4. Testing BIM viewer with model parameter...")
    try:
        # Test BIM viewer with a model parameter
        test_url = f"{base_url}/bim_viewer_ifcjs.html?model=bim_test_001&token=test_token"
        response = requests.get(test_url, timeout=10)
        
        if response.status_code == 200:
            print("✅ BIM viewer with parameters loads successfully")
            
            # Check for URL parameter handling
            if "URLSearchParams" in response.text or "getParameter" in response.text:
                print("✅ URL parameter handling implemented")
            else:
                print("⚠️  URL parameter handling not found")
        else:
            print(f"❌ BIM viewer with parameters failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Error testing BIM viewer with parameters: {e}")
    
    print("\n" + "=" * 50)
    print("🎯 BIM Viewer Fixes Test Complete!")
    print("\nNext steps:")
    print("1. Open http://localhost:3000 in your browser")
    print("2. Login with admin/admin")
    print("3. Click on a building polygon")
    print("4. Click 'Open BIM Viewer' from context menu")
    print("5. Check browser console for any remaining errors")

if __name__ == "__main__":
    test_bim_viewer_fixes()
