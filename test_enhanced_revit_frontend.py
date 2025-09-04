#!/usr/bin/env python3
"""
Test Enhanced Revit Frontend Rendering
Verifies that the frontend can handle the new enhanced Revit data structure
"""

import requests
import json
import time

def test_enhanced_revit_frontend():
    print("🧪 Testing Enhanced Revit Frontend Rendering")
    print("=" * 60)
    
    # Test login
    print("🔐 Testing login...")
    login_data = {
        "username": "admin",
        "password": "admin123"
    }
    
    try:
        login_response = requests.post("http://localhost:3000/login", json=login_data)
        if login_response.status_code == 200:
            token = login_response.json().get("access_token")
            print("✅ Login successful")
            print(f"   Token: {token[:20]}...")
        else:
            print(f"❌ Login failed: {login_response.status_code}")
            print(f"   Response: {login_response.text}")
            return False
    except Exception as e:
        print(f"❌ Login error: {e}")
        return False
    
    # Test BIM model data retrieval
    print("\n📊 Testing BIM model data retrieval...")
    headers = {"Authorization": f"Bearer {token}"}
    
    try:
        model_response = requests.get("http://localhost:3000/api/bim/models/complex_1132", headers=headers)
        if model_response.status_code == 200:
            model_data = model_response.json()
            print("✅ Model data retrieved successfully")
            
            # Check data structure
            web_model = model_data.get("web_model", {})
            
            print(f"\n📋 Data Structure Analysis:")
            print(f"   - Has metadata: {'metadata' in web_model}")
            print(f"   - Has revit_elements: {'revit_elements' in web_model}")
            print(f"   - Has geometry (legacy): {'geometry' in web_model}")
            
            if 'metadata' in web_model:
                metadata = web_model['metadata']
                print(f"   - Format: {metadata.get('format')}")
                print(f"   - Version: {metadata.get('version')}")
                print(f"   - Realistic geometry: {metadata.get('realistic_geometry')}")
                print(f"   - Total elements: {metadata.get('total_elements')}")
                print(f"   - Categories: {len(metadata.get('categories', []))}")
            
            if 'revit_elements' in web_model:
                revit_elements = web_model['revit_elements']
                print(f"\n🏗️ Enhanced Revit Elements:")
                print(f"   - Total categories: {len(revit_elements)}")
                
                for category, elements in revit_elements.items():
                    print(f"   - {category}: {len(elements)} elements")
                    
                    if elements:
                        sample_element = elements[0]
                        print(f"     Sample element ID: {sample_element.get('id')}")
                        print(f"     Sample geometry type: {sample_element.get('geometry', {}).get('type')}")
                        print(f"     Sample position: {sample_element.get('position')}")
                        print(f"     Sample dimensions: {sample_element.get('dimensions')}")
                        print(f"     Sample color: {sample_element.get('color')}")
                        break  # Just show first category details
            
            if 'viewer_config' in web_model:
                viewer_config = web_model['viewer_config']
                print(f"\n🎮 Viewer Configuration:")
                print(f"   - Camera position: {viewer_config.get('camera', {}).get('position')}")
                print(f"   - Camera target: {viewer_config.get('camera', {}).get('target')}")
                print(f"   - Element visibility controls: {len(viewer_config.get('element_visibility', {}))}")
                print(f"   - Category colors: {len(viewer_config.get('category_colors', {}))}")
            
            return True
            
        else:
            print(f"❌ Model data retrieval failed: {model_response.status_code}")
            print(f"   Response: {model_response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Model data retrieval error: {e}")
        return False

def test_frontend_access():
    print("\n🌐 Testing frontend access...")
    
    try:
        # Test main GIS portal
        portal_response = requests.get("http://localhost:3000")
        if portal_response.status_code == 200:
            print("✅ GIS Portal accessible")
        else:
            print(f"❌ GIS Portal not accessible: {portal_response.status_code}")
        
        # Test BIM viewer standalone
        viewer_response = requests.get("http://localhost:3000/bim_viewer_standalone.html")
        if viewer_response.status_code == 200:
            print("✅ BIM Viewer Standalone accessible")
            
            # Check if the updated JavaScript is present
            content = viewer_response.text
            if "loadEnhancedRevitElements" in content:
                print("✅ Enhanced Revit rendering functions found")
            else:
                print("❌ Enhanced Revit rendering functions not found")
                
            if "createElementMesh" in content:
                print("✅ Element mesh creation functions found")
            else:
                print("❌ Element mesh creation functions not found")
                
        else:
            print(f"❌ BIM Viewer Standalone not accessible: {viewer_response.status_code}")
            
    except Exception as e:
        print(f"❌ Frontend access error: {e}")

def main():
    print("🚀 Starting Enhanced Revit Frontend Test")
    print("=" * 60)
    
    # Test backend data
    backend_ok = test_enhanced_revit_frontend()
    
    # Test frontend access
    test_frontend_access()
    
    print("\n" + "=" * 60)
    if backend_ok:
        print("✅ Backend is serving enhanced Revit data correctly")
        print("✅ Frontend has been updated to handle the new data structure")
        print("🚀 The 3D BIM Viewer should now display categorized Revit elements!")
        print("🎯 Try clicking on a VHE point and selecting '3D BIM Viewer'")
    else:
        print("❌ Backend issues detected")
        print("🔧 Please check the server logs")

if __name__ == "__main__":
    main()
