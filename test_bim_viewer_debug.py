#!/usr/bin/env python3
"""
Comprehensive BIM Viewer Debug Test
Simulates the exact browser behavior to identify rendering issues
"""

import requests
import json
import time

def test_bim_viewer_debug():
    print("🔍 Comprehensive BIM Viewer Debug Test")
    print("=" * 60)
    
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
            
            # Simulate frontend: currentModel = data.model
            currentModel = data['model']
            print("✅ currentModel = data.model successful")
            
            # Test the exact frontend logic
            print(f"\n🔍 Testing Frontend Logic Step by Step:")
            
            # Step 1: Check if web_model exists
            if 'web_model' in currentModel:
                web_model = currentModel['web_model']
                print("✅ Step 1: currentModel.web_model exists")
                
                # Step 2: Check if revit_elements exists
                if 'revit_elements' in web_model:
                    revit_elements = web_model['revit_elements']
                    print("✅ Step 2: currentModel.web_model.revit_elements exists")
                    
                    # Step 3: Simulate loadEnhancedRevitElements function
                    print("✅ Step 3: Calling loadEnhancedRevitElements...")
                    simulate_load_enhanced_revit_elements(revit_elements)
                    
                    # Step 4: Check viewer_config
                    if 'viewer_config' in web_model:
                        viewer_config = web_model['viewer_config']
                        print("✅ Step 4: currentModel.web_model.viewer_config exists")
                        simulate_apply_viewer_config(viewer_config)
                    else:
                        print("❌ Step 4: currentModel.web_model.viewer_config does not exist")
                else:
                    print("❌ Step 2: currentModel.web_model.revit_elements does not exist")
                    return False
            else:
                print("❌ Step 1: currentModel.web_model does not exist")
                return False
            
            return True
            
        else:
            print(f"❌ Model data retrieval failed: {model_response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Model data retrieval error: {e}")
        return False

def simulate_load_enhanced_revit_elements(revit_elements):
    """Simulate the loadEnhancedRevitElements function"""
    print(f"\n🏗️ Simulating loadEnhancedRevitElements:")
    print(f"   Categories found: {list(revit_elements.keys())}")
    
    # Simulate creating a group
    print("   ✅ Creating building group (simulated)")
    
    total_elements = 0
    successful_elements = 0
    
    # Process each category
    for category_name, category_elements in revit_elements.items():
        print(f"   📦 Processing category {category_name} with {len(category_elements)} elements")
        
        for element in category_elements:
            total_elements += 1
            
            # Simulate createElementMesh function
            mesh_created = simulate_create_element_mesh(element, category_name)
            if mesh_created:
                successful_elements += 1
                print(f"     ✅ Element {element.get('id')} mesh created successfully")
            else:
                print(f"     ❌ Element {element.get('id')} mesh creation failed")
    
    print(f"   📊 Element creation summary: {successful_elements}/{total_elements} elements created successfully")
    
    # Simulate adding to scene
    print("   ✅ Building group added to scene (simulated)")
    print(f"   🎯 Group would contain {successful_elements} child meshes")

def simulate_create_element_mesh(element, category_name):
    """Simulate the createElementMesh function"""
    try:
        geometry = element.get('geometry', {})
        position = element.get('position', [0, 0, 0])
        dimensions = element.get('dimensions', [1, 1, 1])
        color = element.get('color', [0.8, 0.8, 0.8])
        
        # Validate data
        if not geometry or 'type' not in geometry:
            print(f"       ❌ Invalid geometry data for {element.get('id')}")
            return False
        
        if not position or len(position) != 3:
            print(f"       ❌ Invalid position data for {element.get('id')}: {position}")
            return False
        
        if not dimensions or len(dimensions) != 3:
            print(f"       ❌ Invalid dimensions data for {element.get('id')}: {dimensions}")
            return False
        
        if not color or len(color) != 3:
            print(f"       ❌ Invalid color data for {element.get('id')}: {color}")
            return False
        
        # Simulate geometry creation
        geometry_type = geometry['type']
        if geometry_type in ['extrusion', 'opening', 'room', 'family']:
            print(f"       ✅ Would create BoxGeometry: {dimensions[0]}x{dimensions[1]}x{dimensions[2]}")
        else:
            print(f"       ✅ Would create default BoxGeometry: {dimensions[0]}x{dimensions[1]}x{dimensions[2]}")
        
        # Simulate material creation
        print(f"       ✅ Would create material with color: [{color[0]}, {color[1]}, {color[2]}]")
        
        # Simulate mesh creation
        print(f"       ✅ Would create mesh and position at: [{position[0]}, {position[1]}, {position[2]}]")
        
        return True
        
    except Exception as e:
        print(f"       ❌ Error simulating mesh creation for {element.get('id')}: {e}")
        return False

def simulate_apply_viewer_config(viewer_config):
    """Simulate the applyViewerConfig function"""
    print(f"\n🎮 Simulating applyViewerConfig:")
    
    if 'camera' in viewer_config:
        camera = viewer_config['camera']
        if 'position' in camera:
            print(f"   ✅ Would set camera position to: {camera['position']}")
        if 'target' in camera:
            print(f"   ✅ Would set camera target to: {camera['target']}")
        if 'fov' in camera:
            print(f"   ✅ Would set camera FOV to: {camera['fov']}")
    
    if 'element_visibility' in viewer_config:
        visibility = viewer_config['element_visibility']
        print(f"   ✅ Would set visibility controls: {list(visibility.keys())}")
    
    if 'category_colors' in viewer_config:
        colors = viewer_config['category_colors']
        print(f"   ✅ Would set category colors: {list(colors.keys())}")

def test_frontend_access():
    print(f"\n🌐 Testing frontend access...")
    
    try:
        # Test main GIS portal
        portal_response = requests.get("http://localhost:3000")
        if portal_response.status_code == 200:
            print("✅ GIS Portal accessible")
        else:
            print(f"❌ GIS Portal not accessible: {portal_response.status_code}")
        
        # Test BIM viewer standalone
        viewer_response = requests.get("http://localhost:3000/bim_viewer_standalone.html")
        if viewer_response.status_code == 200:
            print("✅ BIM Viewer Standalone accessible")
            
            # Check if the updated JavaScript is present
            content = viewer_response.text
            if "loadEnhancedRevitElements" in content:
                print("✅ Enhanced Revit rendering functions found")
            else:
                print("❌ Enhanced Revit rendering functions not found")
                
            if "createElementMesh" in content:
                print("✅ Element mesh creation functions found")
            else:
                print("❌ Element mesh creation functions not found")
                
            if "console.log('🔍 loadBuildingGeometry called')" in content:
                print("✅ Enhanced debugging found")
            else:
                print("❌ Enhanced debugging not found")
                
        else:
            print(f"❌ BIM Viewer Standalone not accessible: {viewer_response.status_code}")
            
    except Exception as e:
        print(f"❌ Frontend access error: {e}")

def main():
    print("🚀 Starting Comprehensive BIM Viewer Debug Test")
    print("=" * 60)
    
    # Test backend data and frontend logic
    backend_ok = test_bim_viewer_debug()
    
    # Test frontend access
    test_frontend_access()
    
    print("\n" + "=" * 60)
    if backend_ok:
        print("✅ Backend data and frontend logic simulation successful!")
        print("✅ All data structures are accessible as expected")
        print("✅ The enhanced Revit elements should render correctly")
        print("🎯 The issue might be in the Three.js rendering or browser console errors")
        print("🔧 Please check the browser console for any JavaScript errors")
        print("🔧 Try opening http://localhost:3000/bim_viewer_standalone.html?modelId=complex_1132")
        print("🔧 Look for the detailed console logs with 🔍 emojis")
    else:
        print("❌ Backend issues detected")
        print("🔧 Please check the server logs")

if __name__ == "__main__":
    main()
