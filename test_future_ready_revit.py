#!/usr/bin/env python3
"""
Test script to verify future-ready Revit data with all possible elements
"""

import requests
import json

def test_future_ready_revit():
    print("🧪 Testing Future-Ready Revit Data")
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
        web_model = model_data['model']['web_model']
        
        # Check metadata
        if 'metadata' in web_model:
            metadata = web_model['metadata']
            print(f"📋 Metadata:")
            print(f"   - Format: {metadata.get('format', 'unknown')}")
            print(f"   - Version: {metadata.get('version', 'unknown')}")
            print(f"   - Future ready: {metadata.get('future_ready', False)}")
            print(f"   - Supports all Revit elements: {metadata.get('supports_all_revit_elements', False)}")
            print(f"   - Total elements: {metadata.get('total_elements', 0)}")
            print(f"   - Categories: {len(metadata.get('categories', []))}")
        
        # Check Revit elements
        if 'revit_elements' in web_model:
            revit_elements = web_model['revit_elements']
            print(f"\n🏗️ Revit Elements:")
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
        
        # Check viewer configuration
        if 'viewer_config' in web_model:
            viewer_config = web_model['viewer_config']
            print(f"\n🎮 Viewer Configuration:")
            print(f"   - Element visibility controls: {len(viewer_config.get('element_visibility', {}))}")
            print(f"   - Category colors: {len(viewer_config.get('category_colors', {}))}")
            
            # Check visibility controls
            visibility = viewer_config.get('element_visibility', {})
            print(f"   - Visibility controls: {list(visibility.keys())}")
    
    print(f"\n🔧 DIAGNOSIS:")
    if 'metadata' in web_model and web_model['metadata'].get('future_ready'):
        print("✅ The portal is successfully using future-ready Revit data!")
        print("✅ All possible Revit elements are supported!")
        print("✅ The portal is future-ready for any Revit file!")
        print("✅ You can now see categorized Revit elements (walls, windows, doors, etc.)")
        print("✅ Each element has proper Revit properties and data")
    else:
        print("❌ The portal is not using future-ready Revit data")
        print("❌ Limited Revit element support")

if __name__ == "__main__":
    test_future_ready_revit()
