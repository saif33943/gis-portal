#!/usr/bin/env python3
"""
Test script to check the current state of the BIM viewer
"""

import requests
import json

def test_bim_viewer_current():
    print("🧪 Testing Current BIM Viewer State")
    print("=" * 50)
    
    # Test login
    print("\n1. Testing login...")
    login_response = requests.post('http://localhost:3000/login', 
                                 json={'username': 'admin', 'password': 'admin123'})
    
    if login_response.status_code != 200:
        print(f"❌ Login failed: {login_response.status_code}")
        return False
    
    token = login_response.json()['access_token']
    print("✅ Login successful")
    
    # Test BIM API
    print("\n2. Testing BIM API...")
    headers = {'Authorization': f'Bearer {token}'}
    model_response = requests.get('http://localhost:3000/api/bim/models/complex_1132', headers=headers)
    
    if model_response.status_code != 200:
        print(f"❌ BIM API failed: {model_response.status_code}")
        return False
    
    model_data = model_response.json()
    print("✅ BIM API working")
    
    # Check geometry data
    if 'model' in model_data and 'web_model' in model_data['model']:
        geometry = model_data['model']['web_model']['geometry']
        vertices = geometry.get('vertices', [])
        faces = geometry.get('faces', [])
        
        print(f"   - Vertices: {len(vertices)}")
        print(f"   - Faces: {len(faces)}")
        
        if len(vertices) == 8 and len(faces) == 6:
            print("   ✅ Correct geometry data (8 vertices, 6 faces)")
        else:
            print("   ❌ Incorrect geometry data")
            return False
    
    # Test BIM viewer standalone page
    print("\n3. Testing BIM viewer standalone page...")
    viewer_response = requests.get('http://localhost:3000/bim_viewer_standalone.html')
    
    if viewer_response.status_code != 200:
        print(f"❌ BIM viewer not accessible: {viewer_response.status_code}")
        return False
    
    content = viewer_response.text
    print("✅ BIM viewer page accessible")
    
    # Check for key functions
    required_functions = [
        'loadBuildingGeometry',
        'applyViewerConfig',
        'BufferGeometry',
        'Float32BufferAttribute'
    ]
    
    print("\n4. Checking required functions...")
    for func in required_functions:
        if func in content:
            print(f"   ✅ {func} found")
        else:
            print(f"   ❌ {func} not found")
            return False
    
    # Test complete BIM viewer URL
    print("\n5. Testing complete BIM viewer URL...")
    bim_url = f"http://localhost:3000/bim_viewer_standalone.html?model=complex_1132&token={token}"
    bim_response = requests.get(bim_url)
    
    if bim_response.status_code != 200:
        print(f"❌ BIM viewer with parameters failed: {bim_response.status_code}")
        return False
    
    print("✅ BIM viewer with parameters accessible")
    
    print("\n" + "=" * 50)
    print("🎉 Current State Analysis:")
    print("✅ Login functionality working")
    print("✅ BIM API returning correct geometry (8 vertices, 6 faces)")
    print("✅ BIM viewer page accessible")
    print("✅ All required functions present")
    print("✅ Complete BIM viewer URL working")
    
    print("\n🔧 DIAGNOSIS:")
    print("The system appears to be working correctly.")
    print("If the 3D model is still not visible, try the following:")
    print("\n1. Open browser developer tools (F12)")
    print("2. Go to Console tab")
    print("3. Open the BIM viewer and check for any error messages")
    print("4. Look for messages like:")
    print("   - 'Loading detailed BIM geometry:'")
    print("   - '✅ Detailed BIM geometry loaded successfully'")
    print("   - Any error messages")
    
    print("\n5. If there are no errors, try:")
    print("   - Zooming in/out with mouse wheel")
    print("   - Panning with right mouse button")
    print("   - Rotating with left mouse button")
    print("   - The building might be very small or positioned differently")
    
    print("\n6. Check if the building is visible by:")
    print("   - Looking for a gray rectangular building")
    print("   - The building should be 20x15x6 units in size")
    print("   - It should be centered around the origin")
    
    return True

if __name__ == "__main__":
    try:
        success = test_bim_viewer_current()
        if success:
            print("\n✅ BIM viewer system is working correctly!")
            print("🌐 Please test the BIM viewer in your browser")
            print("🔍 If issues persist, check browser console for errors")
        else:
            print("\n❌ BIM viewer system has issues")
    except Exception as e:
        print(f"\n❌ Test failed with error: {e}")
