#!/usr/bin/env python3
"""
Test script to check web model file path resolution
"""

import os
import json

def test_web_model_path():
    print("🔍 Testing Web Model File Path Resolution")
    print("=" * 50)
    
    model_id = "complex_1132"
    
    # Check possible paths that the API looks for
    possible_paths = [
        f"converted_models/{model_id}_web_model.json",
        f"web_models/{model_id}_web_model.json",
        f"web_models/1132_georeferenced_web.json",  # Specific path for complex_1132
    ]
    
    # Normalize paths for cross-platform compatibility
    possible_paths = [path.replace('\\', '/') for path in possible_paths]
    
    print("📁 Checking possible paths:")
    for path in possible_paths:
        exists = os.path.exists(path)
        print(f"   {path}: {'✅ EXISTS' if exists else '❌ NOT FOUND'}")
        
        if exists:
            try:
                with open(path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                
                geometry = data.get('geometry', {})
                vertices = geometry.get('vertices', [])
                faces = geometry.get('faces', [])
                
                print(f"      - Vertices: {len(vertices)}")
                print(f"      - Faces: {len(faces)}")
                
                if vertices:
                    print(f"      - First vertex: {vertices[0]}")
                    print(f"      - Last vertex: {vertices[-1]}")
                
            except Exception as e:
                print(f"      - Error reading file: {e}")
    
    # Check current working directory
    print(f"\n📂 Current working directory: {os.getcwd()}")
    
    # List all files in web_models directory
    web_models_dir = "web_models"
    if os.path.exists(web_models_dir):
        print(f"\n📁 Files in {web_models_dir}/:")
        for file in os.listdir(web_models_dir):
            file_path = os.path.join(web_models_dir, file)
            size = os.path.getsize(file_path)
            print(f"   - {file} ({size} bytes)")
    else:
        print(f"\n❌ {web_models_dir} directory not found")

if __name__ == "__main__":
    test_web_model_path()
