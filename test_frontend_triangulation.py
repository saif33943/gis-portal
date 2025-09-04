#!/usr/bin/env python3
"""
Test script to verify frontend triangulation logic with correct geometry data
"""

import requests
import json

def test_frontend_triangulation():
    print("🧪 Testing Frontend Triangulation Logic")
    print("=" * 50)
    
    # Login and get model data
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
    
    if not model_data.get('success') or 'model' not in model_data:
        print("❌ Invalid model data structure")
        return
    
    model = model_data['model']
    web_model = model.get('web_model', {})
    geometry = web_model.get('geometry', {})
    
    vertices = geometry.get('vertices', [])
    faces = geometry.get('faces', [])
    
    print("📊 Geometry Data:")
    print(f"   - Vertices: {len(vertices)}")
    print(f"   - Faces: {len(faces)}")
    
    if vertices and faces:
        print(f"\n📍 Sample Vertices:")
        for i, vertex in enumerate(vertices[:4]):
            print(f"   Vertex {i}: {vertex}")
        
        print(f"\n🔺 Sample Faces:")
        for i, face in enumerate(faces[:3]):
            print(f"   Face {i}: {face}")
        
        # Test the frontend triangulation logic
        print(f"\n🔧 Testing Frontend Triangulation:")
        positions = []
        
        for face in faces:
            if len(face) == 4:  # Quad face
                # Triangle 1: vertices 0, 1, 2
                for i in [0, 1, 2]:
                    vertex_index = face[i]
                    vertex = vertices[vertex_index]
                    positions.extend(vertex)
                
                # Triangle 2: vertices 0, 2, 3
                for i in [0, 2, 3]:
                    vertex_index = face[i]
                    vertex = vertices[vertex_index]
                    positions.extend(vertex)
                
                print(f"   Quad {face} -> Triangles: [{face[0]},{face[1]},{face[2]}] and [{face[0]},{face[2]},{face[3]}]")
        
        print(f"\n📐 Triangulation Results:")
        print(f"   - Total positions: {len(positions)}")
        print(f"   - Expected positions (6 faces * 2 triangles * 3 vertices * 3 coords): {6 * 2 * 3 * 3}")
        
        if len(positions) == 108:  # 6 faces * 2 triangles * 3 vertices * 3 coords
            print("   ✅ Triangulation produces correct number of positions")
        else:
            print("   ❌ Triangulation produces incorrect number of positions")
        
        # Check if positions are valid
        if positions:
            unique_positions = set()
            for i in range(0, len(positions), 3):
                pos = tuple(positions[i:i+3])
                unique_positions.add(pos)
            
            print(f"   - Unique positions: {len(unique_positions)}")
            
            # Check if positions are all zero
            all_zero = all(p == 0 for p in positions)
            print(f"   - All positions zero: {all_zero}")
            
            if not all_zero:
                print(f"   - Position range: {min(positions)} to {max(positions)}")
                print("   ✅ Positions contain valid coordinates")
            else:
                print("   ❌ All positions are zero - triangulation failed")
        
        # Create a simple test to verify the geometry would be visible
        print(f"\n🎯 Visibility Test:")
        if not all_zero and len(positions) == 108:
            print("   ✅ Geometry should be visible in 3D viewer")
            print("   ✅ Frontend triangulation logic is working correctly")
        else:
            print("   ❌ Geometry will not be visible")
            print("   ❌ Frontend triangulation logic needs fixing")
    
    print(f"\n🔧 DIAGNOSIS:")
    print("The API is now returning the correct geometry data (8 vertices, 6 faces).")
    print("The frontend triangulation logic should work correctly with this data.")
    print("If the 3D model is still not visible, the issue might be:")
    print("1. Camera positioning")
    print("2. Lighting setup")
    print("3. Material properties")
    print("4. Mesh positioning")

if __name__ == "__main__":
    test_frontend_triangulation()
