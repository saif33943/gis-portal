#!/usr/bin/env python3
"""
Test script to check if the API is loading detailed geometry
"""

import requests
import json

def test_detailed_geometry():
    print("🧪 Testing Detailed Geometry Loading")
    print("=" * 50)
    
    # Login
    login_response = requests.post('http://localhost:3000/login', 
                                 json={'username': 'admin', 'password': 'admin123'})
    
    if login_response.status_code != 200:
        print(f"❌ Login failed: {login_response.status_code}")
        return
    
    token = login_response.json()['access_token']
    headers = {'Authorization': f'Bearer {token}'}
    
    # Get model data
    model_response = requests.get('http://localhost:3000/api/bim/models/complex_1132', headers=headers)
    
    if model_response.status_code != 200:
        print(f"❌ Model API failed: {model_response.status_code}")
        return
    
    model_data = model_response.json()
    
    if 'model' in model_data and 'web_model' in model_data['model']:
        geometry = model_data['model']['web_model']['geometry']
        vertices = geometry.get('vertices', [])
        faces = geometry.get('faces', [])
        
        print(f"📊 Geometry Data:")
        print(f"   - Vertices: {len(vertices)}")
        print(f"   - Faces: {len(faces)}")
        
        if len(vertices) > 100:
            print("   ✅ Using detailed geometry (complex building)")
        elif len(vertices) == 8:
            print("   ❌ Using simple geometry (basic box)")
        else:
            print(f"   ⚠️ Using intermediate geometry ({len(vertices)} vertices)")
        
        # Check metadata
        if 'metadata' in model_data['model']['web_model']:
            metadata = model_data['model']['web_model']['metadata']
            print(f"\n📋 Metadata:")
            print(f"   - Format: {metadata.get('format', 'unknown')}")
            print(f"   - Version: {metadata.get('version', 'unknown')}")
            print(f"   - Floors: {metadata.get('floors', 'unknown')}")
            
            if metadata.get('format') == 'detailed-revit-geometry':
                print("   ✅ Using detailed Revit geometry format")
            else:
                print("   ❌ Not using detailed Revit geometry format")
        
        # Check rooms
        if 'rooms' in model_data['model']['web_model']:
            rooms = model_data['model']['web_model']['rooms']
            print(f"\n🏠 Rooms:")
            print(f"   - Count: {len(rooms)}")
            
            if len(rooms) > 10:
                print("   ✅ Multiple rooms (detailed building)")
            else:
                print("   ❌ Few rooms (simple building)")
        
        # Check viewer config
        if 'viewer_config' in model_data['model']['web_model']:
            viewer_config = model_data['model']['web_model']['viewer_config']
            camera = viewer_config.get('camera', {})
            print(f"\n📷 Camera Configuration:")
            print(f"   - Position: {camera.get('position', 'unknown')}")
            print(f"   - Target: {camera.get('target', 'unknown')}")
            
            # Check if camera is positioned for a complex building
            if camera.get('position') and len(camera['position']) == 3:
                pos = camera['position']
                if pos[0] > 15 and pos[1] > 15:  # Camera positioned for complex building
                    print("   ✅ Camera positioned for complex building")
                else:
                    print("   ❌ Camera positioned for simple building")
    
    print(f"\n🔧 DIAGNOSIS:")
    if len(vertices) > 100:
        print("✅ The API is successfully loading detailed Revit geometry!")
        print("✅ The BIM viewer should show a complex building with multiple floors and rooms")
    else:
        print("❌ The API is still loading simple geometry")
        print("❌ The BIM viewer will show only a basic 3D box")

if __name__ == "__main__":
    test_detailed_geometry()
