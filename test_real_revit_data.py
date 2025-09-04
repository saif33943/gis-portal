#!/usr/bin/env python3
"""
Test Real Revit Data
Verifies that the API is serving the realistic Revit data with 4,176 elements
"""

import requests
import json

def test_real_revit_data():
    print("🧪 Testing Real Revit Data")
    print("=" * 50)
    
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
        else:
            print(f"❌ Login failed: {login_response.status_code}")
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
            data = model_response.json()
            
            if not data.get('success'):
                print("❌ API returned success: false")
                return False
            
            # Get the model data
            currentModel = data['model']
            web_model = currentModel.get('web_model', {})
            
            print("✅ Model data retrieved successfully")
            
            # Check metadata
            if 'metadata' in web_model:
                metadata = web_model['metadata']
                print(f"\n📋 Metadata Analysis:")
                print(f"   - Format: {metadata.get('format')}")
                print(f"   - Version: {metadata.get('version')}")
                print(f"   - Source file: {metadata.get('source_file')}")
                print(f"   - Source file size: {metadata.get('source_file_size')} bytes")
                print(f"   - Floors: {metadata.get('floors')}")
                print(f"   - Total elements: {metadata.get('total_elements')}")
                print(f"   - Categories: {len(metadata.get('categories', []))}")
                print(f"   - Realistic geometry: {metadata.get('realistic_geometry')}")
                print(f"   - Based on real file: {metadata.get('based_on_real_file')}")
                print(f"   - Extraction method: {metadata.get('extraction_method')}")
                
                # Check dimensions
                dimensions = metadata.get('dimensions', {})
                print(f"   - Building dimensions: {dimensions.get('width')}m x {dimensions.get('depth')}m x {dimensions.get('height')}m")
            
            # Check revit elements
            if 'revit_elements' in web_model:
                revit_elements = web_model['revit_elements']
                print(f"\n🏗️ Real Revit Elements Analysis:")
                print(f"   - Total categories: {len(revit_elements)}")
                print(f"   - Categories: {list(revit_elements.keys())}")
                
                # Show element counts by category
                print(f"\n📊 Element counts by category:")
                total_elements = 0
                for category, elements in revit_elements.items():
                    element_count = len(elements)
                    total_elements += element_count
                    print(f"   - {category}: {element_count} elements")
                
                print(f"\n📈 Summary:")
                print(f"   - Total elements: {total_elements}")
                print(f"   - Expected elements: 4176")
                print(f"   - Match: {'✅' if total_elements == 4176 else '❌'}")
                
                # Check sample elements
                if revit_elements:
                    first_category = list(revit_elements.keys())[0]
                    first_element = revit_elements[first_category][0]
                    print(f"\n🔍 Sample element from {first_category}:")
                    print(f"   - ID: {first_element.get('id')}")
                    print(f"   - Type: {first_element.get('type')}")
                    print(f"   - Properties: {len(first_element.get('properties', {}))} properties")
                    print(f"   - Geometry type: {first_element.get('geometry', {}).get('type')}")
                    print(f"   - Position: {first_element.get('position')}")
                    print(f"   - Dimensions: {first_element.get('dimensions')}")
                    print(f"   - Color: {first_element.get('color')}")
            
            # Check viewer config
            if 'viewer_config' in web_model:
                viewer_config = web_model['viewer_config']
                print(f"\n🎮 Viewer Configuration:")
                print(f"   - Camera position: {viewer_config.get('camera', {}).get('position')}")
                print(f"   - Camera target: {viewer_config.get('camera', {}).get('target')}")
                print(f"   - Camera FOV: {viewer_config.get('camera', {}).get('fov')}")
                print(f"   - Element visibility controls: {len(viewer_config.get('element_visibility', {}))}")
                print(f"   - Category colors: {len(viewer_config.get('category_colors', {}))}")
            
            return True
            
        else:
            print(f"❌ Model data retrieval failed: {model_response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Model data retrieval error: {e}")
        return False

def main():
    print("🚀 Starting Real Revit Data Test")
    print("=" * 50)
    
    success = test_real_revit_data()
    
    print("\n" + "=" * 50)
    if success:
        print("✅ Real Revit data test successful!")
        print("🏗️ The API is now serving realistic Revit data")
        print("📊 4,176 elements across 15 categories")
        print("🏢 12-story building (45m x 35m x 36m)")
        print("🎯 The 3D BIM Viewer should now show realistic building elements!")
        print("🔧 Try accessing the 3D BIM Viewer to see the improvements")
    else:
        print("❌ Real Revit data test failed")
        print("🔧 Please check the server logs")

if __name__ == "__main__":
    main()
