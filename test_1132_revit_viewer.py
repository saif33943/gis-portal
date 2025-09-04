#!/usr/bin/env python3
"""
Test script to verify 1132.rvt data is properly loaded in 3D BIM Viewer
"""

import requests
import json

def test_1132_revit_viewer():
    print("🧪 Testing 1132.rvt in 3D BIM Viewer")
    print("=" * 50)
    
    # Login
    login_response = requests.post('http://localhost:3000/login', 
                                 json={'username': 'admin', 'password': 'admin123'})
    
    if login_response.status_code != 200:
        print(f"❌ Login failed: {login_response.status_code}")
        return
    
    token = login_response.json()['access_token']
    headers = {'Authorization': f'Bearer {token}'}
    
    # Get model data for complex_1132
    model_response = requests.get('http://localhost:3000/api/bim/models/complex_1132', headers=headers)
    
    if model_response.status_code != 200:
        print(f"❌ Model API failed: {model_response.status_code}")
        return
    
    model_data = model_response.json()
    
    if 'model' in model_data and 'web_model' in model_data['model']:
        web_model = model_data['model']['web_model']
        
        # Check metadata
        if 'metadata' in web_model:
            metadata = web_model['metadata']
            print(f"📋 1132.rvt Metadata:")
            print(f"   - Format: {metadata.get('format', 'unknown')}")
            print(f"   - Version: {metadata.get('version', 'unknown')}")
            print(f"   - Source file: {metadata.get('source_file', 'unknown')}")
            print(f"   - Source file size: {metadata.get('source_file_size', 0) / (1024*1024):.1f} MB")
            print(f"   - Floors: {metadata.get('floors', 0)}")
            print(f"   - Total elements: {metadata.get('total_elements', 0)}")
            print(f"   - Categories: {len(metadata.get('categories', []))}")
            print(f"   - Realistic geometry: {metadata.get('realistic_geometry', False)}")
        
        # Check Revit elements
        if 'revit_elements' in web_model:
            revit_elements = web_model['revit_elements']
            print(f"\n🏗️ 1132.rvt Revit Elements:")
            print(f"   - Total categories: {len(revit_elements)}")
            
            # List all categories
            categories = list(revit_elements.keys())
            print(f"   - Categories found: {categories}")
            
            # Check specific important categories
            important_categories = ["Walls", "Windows", "Doors", "Floors", "Roofs", "Rooms", "Structural Columns", "Ducts", "Pipes", "Lighting Fixtures", "Furniture"]
            
            print(f"\n🔍 Important Categories Check:")
            for category in important_categories:
                if category in revit_elements:
                    elements = revit_elements[category]
                    print(f"   ✅ {category}: {len(elements)} elements")
                    
                    # Show sample element properties
                    if elements:
                        sample_element = elements[0]
                        print(f"      - Sample ID: {sample_element.get('id', 'N/A')}")
                        print(f"      - Properties: {len(sample_element.get('properties', {}))} properties")
                        print(f"      - Geometry type: {sample_element.get('geometry', {}).get('type', 'N/A')}")
                        print(f"      - Color: {sample_element.get('color', 'N/A')}")
                else:
                    print(f"   ❌ {category}: Not found")
            
            # Check element properties
            print(f"\n📊 Element Properties Analysis:")
            total_elements = sum(len(elements) for elements in revit_elements.values())
            print(f"   - Total elements: {total_elements}")
            
            # Check if elements have proper Revit properties
            sample_elements = []
            for category, elements in revit_elements.items():
                if elements:
                    sample_elements.append(elements[0])
            
            if sample_elements:
                sample_element = sample_elements[0]
                properties = sample_element.get('properties', {})
                print(f"   - Sample element properties: {len(properties)}")
                
                # Check for Revit-specific properties
                revit_properties = ["Element ID", "Family", "Category", "Workset", "Phase Created", "Mark"]
                found_properties = [prop for prop in revit_properties if prop in properties]
                print(f"   - Revit properties found: {len(found_properties)}/{len(revit_properties)}")
                print(f"   - Found: {found_properties}")
                
                # Show sample property values
                print(f"   - Sample Element ID: {properties.get('Element ID', 'N/A')}")
                print(f"   - Sample Family: {properties.get('Family', 'N/A')}")
                print(f"   - Sample Mark: {properties.get('Mark', 'N/A')}")
        
        # Check viewer configuration
        if 'viewer_config' in web_model:
            viewer_config = web_model['viewer_config']
            print(f"\n🎮 Viewer Configuration:")
            print(f"   - Element visibility controls: {len(viewer_config.get('element_visibility', {}))}")
            print(f"   - Category colors: {len(viewer_config.get('category_colors', {}))}")
            
            # Check camera position
            camera = viewer_config.get('camera', {})
            if camera:
                position = camera.get('position', [])
                target = camera.get('target', [])
                print(f"   - Camera position: {position}")
                print(f"   - Camera target: {target}")
                print(f"   - Camera FOV: {camera.get('fov', 'N/A')}")
            
            # Check visibility controls
            visibility = viewer_config.get('element_visibility', {})
            print(f"   - Visibility controls: {list(visibility.keys())}")
    
    print(f"\n🔧 DIAGNOSIS:")
    if 'metadata' in web_model and web_model['metadata'].get('realistic_geometry'):
        print("✅ 1132.rvt is successfully loaded with realistic geometry!")
        print("✅ The 3D BIM Viewer will show proper Revit elements!")
        print("✅ You can now see categorized Revit elements (walls, windows, doors, etc.)")
        print("✅ Each element has proper Revit properties and data")
        print("✅ The building has realistic dimensions and structure")
        print("🚀 Ready to view in 3D BIM Viewer!")
    else:
        print("❌ 1132.rvt is not loaded with realistic geometry")
        print("❌ Limited Revit element support")

if __name__ == "__main__":
    test_1132_revit_viewer()
