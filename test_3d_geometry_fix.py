#!/usr/bin/env python3
"""
Test script to verify the 3D geometry fix
"""

import requests
import time

def test_3d_geometry_fix():
    print("🧪 Testing 3D Geometry Fix")
    print("=" * 40)
    
    # Test login
    print("\n1. Testing login...")
    login_response = requests.post('http://localhost:3000/login', 
                                 json={'username': 'admin', 'password': 'admin123'})
    
    if login_response.status_code != 200:
        print(f"❌ Login failed: {login_response.status_code}")
        return False
    
    token = login_response.json()['access_token']
    print("✅ Login successful")
    
    # Test BIM viewer standalone page
    print("\n2. Testing BIM viewer standalone page...")
    viewer_response = requests.get('http://localhost:3000/bim_viewer_standalone.html')
    
    if viewer_response.status_code != 200:
        print(f"❌ BIM viewer not accessible: {viewer_response.status_code}")
        return False
    
    content = viewer_response.text
    print("✅ BIM viewer page accessible")
    
    # Check for the fixed triangle conversion logic
    print("\n3. Checking for fixed triangle conversion logic...")
    
    # Look for the corrected triangulation code
    if "Triangle 2: vertices 0, 2, 3" in content:
        print("✅ Fixed triangulation logic found")
    else:
        print("❌ Fixed triangulation logic not found")
        return False
    
    # Check for proper indices array usage
    if "const indices = [0, 2, 3];" in content:
        print("✅ Proper indices array usage found")
    else:
        print("❌ Proper indices array usage not found")
        return False
    
    # Test BIM API with authentication
    print("\n4. Testing BIM API with authentication...")
    headers = {'Authorization': f'Bearer {token}'}
    model_response = requests.get('http://localhost:3000/api/bim/models/complex_1132', headers=headers)
    
    if model_response.status_code != 200:
        print(f"❌ BIM model API failed: {model_response.status_code}")
        return False
    
    model_data = model_response.json()
    print("✅ BIM model API working")
    
    # Check geometry data
    if 'success' in model_data and model_data['success'] and 'model' in model_data:
        if 'web_model' in model_data['model'] and 'geometry' in model_data['model']['web_model']:
            geometry = model_data['model']['web_model']['geometry']
            vertices_count = len(geometry.get('vertices', []))
            faces_count = len(geometry.get('faces', []))
            
            print(f"   - Vertices: {vertices_count}")
            print(f"   - Faces: {faces_count}")
            
            if vertices_count > 0 and faces_count > 0:
                print("✅ Geometry data available")
            else:
                print("❌ No geometry data")
                return False
        else:
            print("❌ No web_model.geometry found in model structure")
            print(f"   Model keys: {list(model_data['model'].keys())}")
            return False
    else:
        print("❌ No model data found")
        print(f"   Available keys: {list(model_data.keys())}")
        return False
    
    # Test the complete BIM viewer URL
    print("\n5. Testing complete BIM viewer URL...")
    bim_url = f"http://localhost:3000/bim_viewer_standalone.html?model=complex_1132&token={token}"
    bim_response = requests.get(bim_url)
    
    if bim_response.status_code != 200:
        print(f"❌ BIM viewer with parameters failed: {bim_response.status_code}")
        return False
    
    print("✅ BIM viewer with parameters accessible")
    
    print("\n" + "=" * 40)
    print("🎉 3D Geometry Fix Test Results:")
    print("✅ Login functionality working")
    print("✅ BIM viewer page accessible")
    print("✅ Fixed triangulation logic implemented")
    print("✅ BIM API returning geometry data")
    print("✅ Complete BIM viewer URL working")
    
    print("\n🔧 Next Steps:")
    print("1. Open http://localhost:3000 in your browser")
    print("2. Log in with admin/admin123")
    print("3. Click on a VHE point on the map")
    print("4. Select '3D BIM Viewer' from the context menu")
    print("5. The 3D model should now display properly with visible geometry")
    
    return True

if __name__ == "__main__":
    try:
        success = test_3d_geometry_fix()
        if success:
            print("\n✅ 3D geometry fix is ready for testing!")
            print("🌐 Please test the BIM viewer in your browser")
        else:
            print("\n❌ 3D geometry fix test failed")
    except Exception as e:
        print(f"\n❌ Test failed with error: {e}")
