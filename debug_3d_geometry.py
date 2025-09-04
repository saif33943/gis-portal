#!/usr/bin/env python3
"""
Debug script for 3D geometry loading issue
"""

import json
import requests

def test_geometry_data():
    print("🔍 Debugging 3D Geometry Loading Issue")
    print("=" * 50)
    
    # Test login and get token
    print("\n1. Getting authentication token...")
    login_response = requests.post('http://localhost:3000/login', 
                                 json={'username': 'admin', 'password': 'admin123'})
    
    if login_response.status_code != 200:
        print(f"❌ Login failed: {login_response.status_code}")
        return
    
    token = login_response.json()['access_token']
    headers = {'Authorization': f'Bearer {token}'}
    print("✅ Login successful")
    
    # Test BIM model data
    print("\n2. Testing BIM model data...")
    model_response = requests.get('http://localhost:3000/api/bim/models/complex_1132', headers=headers)
    
    if model_response.status_code != 200:
        print(f"❌ Model data failed: {model_response.status_code}")
        return
    
    model_data = model_response.json()
    print("✅ Model data retrieved")
    
    # Analyze geometry data
    if 'web_model' in model_data and 'geometry' in model_data['web_model']:
        geometry = model_data['web_model']['geometry']
        
        print(f"\n3. Geometry Analysis:")
        print(f"   - Vertices count: {len(geometry.get('vertices', []))}")
        print(f"   - Faces count: {len(geometry.get('faces', []))}")
        print(f"   - Materials count: {len(geometry.get('materials', []))}")
        
        # Check vertices
        vertices = geometry.get('vertices', [])
        if vertices:
            print(f"\n   - First 3 vertices:")
            for i, vertex in enumerate(vertices[:3]):
                print(f"     Vertex {i}: {vertex}")
        
        # Check faces
        faces = geometry.get('faces', [])
        if faces:
            print(f"\n   - All faces:")
            for i, face in enumerate(faces):
                print(f"     Face {i}: {face} (length: {len(face)})")
        
        # Check materials
        materials = geometry.get('materials', [])
        if materials:
            print(f"\n   - Materials:")
            for i, material in enumerate(materials):
                print(f"     Material {i}: {material}")
        
        # Test the triangle conversion logic
        print(f"\n4. Testing Triangle Conversion Logic:")
        positions = []
        
        for face in faces:
            if len(face) == 4:  # Quad face
                print(f"   Converting quad face {face} to triangles...")
                
                # First triangle
                for i in range(3):
                    vertex_index = face[i]
                    vertex = vertices[vertex_index]
                    positions.extend(vertex)
                    print(f"     Triangle 1, vertex {i}: index={vertex_index}, pos={vertex}")
                
                # Second triangle (incorrect in current code!)
                positions.extend(vertices[face[0]])  # This is wrong!
                positions.extend(vertices[face[2]])
                positions.extend(vertices[face[3]])
                print(f"     Triangle 2: indices=[{face[0]}, {face[2]}, {face[3]}]")
                
            elif len(face) == 3:  # Triangle face
                print(f"   Processing triangle face {face}...")
                for i in range(3):
                    vertex_index = face[i]
                    vertex = vertices[vertex_index]
                    positions.extend(vertex)
                    print(f"     Vertex {i}: index={vertex_index}, pos={vertex}")
        
        print(f"\n   - Total positions array length: {len(positions)}")
        print(f"   - Expected length (3 coords per vertex): {len(positions) // 3}")
        
        # Check if the geometry would be visible
        print(f"\n5. Visibility Analysis:")
        if len(positions) > 0:
            print(f"   ✅ Geometry has vertices")
            
            # Check if vertices are not all at the same position
            unique_positions = set()
            for i in range(0, len(positions), 3):
                pos = tuple(positions[i:i+3])
                unique_positions.add(pos)
            
            print(f"   - Unique vertex positions: {len(unique_positions)}")
            if len(unique_positions) > 1:
                print(f"   ✅ Geometry has multiple unique vertices")
            else:
                print(f"   ❌ All vertices are at the same position!")
        else:
            print(f"   ❌ No vertices generated")
    
    # Test viewer configuration
    if 'web_model' in model_data and 'viewer_config' in model_data['web_model']:
        viewer_config = model_data['web_model']['viewer_config']
        print(f"\n6. Viewer Configuration:")
        print(f"   - Camera position: {viewer_config.get('camera', {}).get('position', 'N/A')}")
        print(f"   - Camera target: {viewer_config.get('camera', {}).get('target', 'N/A')}")
        print(f"   - Lighting ambient: {viewer_config.get('lighting', {}).get('ambient', 'N/A')}")
        print(f"   - Lighting directional: {viewer_config.get('lighting', {}).get('directional', 'N/A')}")
    
    print(f"\n" + "=" * 50)
    print(f"🔧 DIAGNOSIS:")
    print(f"The issue is likely in the triangle conversion logic in loadBuildingGeometry().")
    print(f"The current code incorrectly converts quads to triangles by reusing vertices.")
    print(f"This creates degenerate triangles that don't render properly.")
    print(f"\n💡 SOLUTION:")
    print(f"Fix the quad-to-triangle conversion to use proper triangulation.")

def test_web_model_file():
    print("\n📁 Testing Web Model File Directly")
    print("=" * 30)
    
    try:
        with open('web_models/1132_georeferenced_web.json', 'r') as f:
            web_model = json.load(f)
        
        geometry = web_model.get('geometry', {})
        vertices = geometry.get('vertices', [])
        faces = geometry.get('faces', [])
        
        print(f"✅ Web model file loaded")
        print(f"   - Vertices: {len(vertices)}")
        print(f"   - Faces: {len(faces)}")
        
        # Test proper triangulation
        print(f"\n🔧 Testing Proper Triangulation:")
        positions = []
        
        for face in faces:
            if len(face) == 4:  # Quad face
                # Proper triangulation: split quad into two triangles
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
        
        print(f"   - Total positions: {len(positions)}")
        print(f"   - Expected triangles: {len(positions) // 9}")  # 3 vertices * 3 coords per triangle
        
    except Exception as e:
        print(f"❌ Error reading web model file: {e}")

if __name__ == "__main__":
    test_geometry_data()
    test_web_model_file()
