#!/usr/bin/env python3
"""
Test Frontend Data Access
Simulate the browser's data loading process to verify frontend can access enhanced Revit data
"""

import requests
import json

def test_frontend_data_access():
    print("🧪 Testing Frontend Data Access")
    print("=" * 50)
    
    # Simulate login
    print("🔐 Simulating login...")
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
    
    # Simulate model data loading (like the frontend does)
    print("\n📊 Simulating model data loading...")
    headers = {"Authorization": f"Bearer {token}"}
    
    try:
        model_response = requests.get("http://localhost:3000/api/bim/models/complex_1132", headers=headers)
        if model_response.status_code == 200:
            data = model_response.json()
            
            if not data.get('success'):
                print("❌ API returned success: false")
                return False
            
            # Simulate frontend: currentModel = data.model
            currentModel = data['model']
            print("✅ currentModel = data.model successful")
            
            # Test frontend data access patterns
            print(f"\n🔍 Testing Frontend Data Access Patterns:")
            
            # Test 1: Check if web_model exists
            if hasattr(currentModel, 'web_model') or 'web_model' in currentModel:
                print("✅ currentModel.web_model exists")
                web_model = currentModel['web_model']
            else:
                print("❌ currentModel.web_model does not exist")
                return False
            
            # Test 2: Check if revit_elements exists
            if hasattr(web_model, 'revit_elements') or 'revit_elements' in web_model:
                print("✅ currentModel.web_model.revit_elements exists")
                revit_elements = web_model['revit_elements']
            else:
                print("❌ currentModel.web_model.revit_elements does not exist")
                return False
            
            # Test 3: Check categories
            categories = list(revit_elements.keys())
            print(f"✅ Found {len(categories)} categories: {categories}")
            
            # Test 4: Check first category elements
            if categories:
                first_category = categories[0]
                elements = revit_elements[first_category]
                print(f"✅ {first_category} has {len(elements)} elements")
                
                if elements:
                    first_element = elements[0]
                    print(f"   - First element ID: {first_element.get('id')}")
                    print(f"   - First element category: {first_element.get('category')}")
                    print(f"   - First element geometry type: {first_element.get('geometry', {}).get('type')}")
                    print(f"   - First element position: {first_element.get('position')}")
                    print(f"   - First element dimensions: {first_element.get('dimensions')}")
                    print(f"   - First element color: {first_element.get('color')}")
            
            # Test 5: Check viewer_config
            if hasattr(web_model, 'viewer_config') or 'viewer_config' in web_model:
                print("✅ currentModel.web_model.viewer_config exists")
                viewer_config = web_model['viewer_config']
                
                if 'camera' in viewer_config:
                    camera = viewer_config['camera']
                    print(f"   - Camera position: {camera.get('position')}")
                    print(f"   - Camera target: {camera.get('target')}")
                    print(f"   - Camera FOV: {camera.get('fov')}")
                
                if 'element_visibility' in viewer_config:
                    visibility = viewer_config['element_visibility']
                    print(f"   - Visibility controls: {list(visibility.keys())}")
                
                if 'category_colors' in viewer_config:
                    colors = viewer_config['category_colors']
                    print(f"   - Category colors: {list(colors.keys())}")
            else:
                print("❌ currentModel.web_model.viewer_config does not exist")
            
            # Test 6: Simulate the loadEnhancedRevitElements function logic
            print(f"\n🏗️ Simulating loadEnhancedRevitElements Logic:")
            
            # Create a group to hold all building elements (simulate Three.js Group)
            building_elements = []
            
            # Process each category
            for category_name, category_elements in revit_elements.items():
                print(f"   Processing category {category_name} with {len(category_elements)} elements")
                
                for element in category_elements:
                    # Simulate createElementMesh function
                    try:
                        geometry = element.get('geometry', {})
                        position = element.get('position', [0, 0, 0])
                        dimensions = element.get('dimensions', [1, 1, 1])
                        color = element.get('color', [0.8, 0.8, 0.8])
                        
                        # Simulate geometry creation based on type
                        geometry_type = geometry.get('type', 'extrusion')
                        
                        # Simulate mesh creation (just count for now)
                        building_elements.append({
                            'id': element.get('id'),
                            'category': category_name,
                            'type': geometry_type,
                            'position': position,
                            'dimensions': dimensions,
                            'color': color
                        })
                        
                    except Exception as e:
                        print(f"     ❌ Error processing element {element.get('id')}: {e}")
            
            print(f"   ✅ Successfully processed {len(building_elements)} elements")
            
            # Show sample elements
            print(f"\n📋 Sample Processed Elements:")
            for i, element in enumerate(building_elements[:5]):  # Show first 5
                print(f"   {i+1}. {element['id']} ({element['category']}) - {element['type']}")
                print(f"      Position: {element['position']}")
                print(f"      Dimensions: {element['dimensions']}")
                print(f"      Color: {element['color']}")
            
            return True
            
        else:
            print(f"❌ Model data loading failed: {model_response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Model data loading error: {e}")
        return False

def main():
    print("🚀 Starting Frontend Data Access Test")
    print("=" * 50)
    
    success = test_frontend_data_access()
    
    print("\n" + "=" * 50)
    if success:
        print("✅ Frontend data access simulation successful!")
        print("✅ All data structures are accessible as expected")
        print("✅ The enhanced Revit elements should render correctly")
        print("🎯 The issue might be in the Three.js rendering or browser console errors")
        print("🔧 Check the browser console for any JavaScript errors")
    else:
        print("❌ Frontend data access simulation failed")
        print("🔧 Check the API response structure")

if __name__ == "__main__":
    main()
