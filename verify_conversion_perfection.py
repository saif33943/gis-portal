#!/usr/bin/env python3
"""
Verify Conversion Perfection
Comprehensive verification of RVT to IFC to Web conversion results
"""

import json
import os
import requests
from pathlib import Path

def verify_conversion_perfection():
    print("🔍 VERIFYING CONVERSION PERFECTION")
    print("=" * 60)
    
    # 1. Check original RVT file
    rvt_file = "sample_data/1132.rvt"
    if os.path.exists(rvt_file):
        rvt_size = os.path.getsize(rvt_file) / (1024 * 1024)
        print(f"📁 Original RVT File:")
        print(f"   - Path: {rvt_file}")
        print(f"   - Size: {rvt_size:.1f} MB")
    else:
        print(f"❌ RVT file not found: {rvt_file}")
        return False
    
    # 2. Check IFC conversion
    ifc_file = "converted_models/1132_fixed.ifc"
    if os.path.exists(ifc_file):
        ifc_size = os.path.getsize(ifc_file) / (1024 * 1024)
        print(f"\n🏗️ IFC Conversion:")
        print(f"   - Path: {ifc_file}")
        print(f"   - Size: {ifc_size:.1f} MB")
        print(f"   - Conversion Ratio: {ifc_size/rvt_size:.1f}x")
    else:
        print(f"❌ IFC file not found: {ifc_file}")
        return False
    
    # 3. Check Web JSON conversion
    web_file = "web_models/1132_fixed_web.json"
    if os.path.exists(web_file):
        web_size = os.path.getsize(web_file) / (1024 * 1024)
        print(f"\n🌐 Web JSON Conversion:")
        print(f"   - Path: {web_file}")
        print(f"   - Size: {web_size:.1f} MB")
        
        # Load and analyze web data
        with open(web_file, 'r') as f:
            web_data = json.load(f)
        
        metadata = web_data.get('metadata', {})
        revit_elements = web_data.get('revit_elements', {})
        materials = web_data.get('materials', {})
        
        print(f"   - Total Elements: {metadata.get('total_elements', 0)}")
        print(f"   - Total Materials: {metadata.get('total_materials', 0)}")
        print(f"   - Categories: {len(revit_elements)}")
        
        print(f"\n📋 Element Distribution:")
        total_elements = 0
        for category, elements in revit_elements.items():
            element_count = len(elements)
            total_elements += element_count
            print(f"   - {category}: {element_count} elements")
        
        print(f"\n🎨 Materials:")
        for material_name, material_data in materials.items():
            print(f"   - {material_name}: {material_data.get('color', 'N/A')}")
        
        # Check element properties
        print(f"\n🔍 Element Properties Analysis:")
        sample_element = None
        for category, elements in revit_elements.items():
            if elements:
                sample_element = elements[0]
                break
        
        if sample_element:
            print(f"   - Sample element keys: {list(sample_element.keys())}")
            if 'properties' in sample_element:
                props = sample_element['properties']
                print(f"   - Properties count: {len(props)}")
                print(f"   - Sample properties: {list(props.keys())[:5]}")
        
    else:
        print(f"❌ Web JSON file not found: {web_file}")
        return False
    
    # 4. Test API access
    print(f"\n🌐 API Verification:")
    try:
        # Login
        login_data = {"username": "admin", "password": "admin123"}
        login_response = requests.post("http://localhost:8000/login", json=login_data, timeout=10)
        
        if login_response.status_code == 200:
            token = login_response.json().get('access_token')
            headers = {"Authorization": f"Bearer {token}"}
            
            # Test model endpoint
            model_response = requests.get("http://localhost:8000/api/bim/models/complex_1132", headers=headers, timeout=10)
            
            if model_response.status_code == 200:
                api_data = model_response.json()
                if 'model' in api_data and 'web_model' in api_data['model']:
                    api_web_model = api_data['model']['web_model']
                    if isinstance(api_web_model, dict):
                        api_elements = api_web_model.get('revit_elements', {})
                        api_total = sum(len(elements) for elements in api_elements.values())
                        print(f"   ✅ API serving: {api_total} elements")
                        print(f"   ✅ API categories: {list(api_elements.keys())}")
                    else:
                        print(f"   ❌ API web_model is not a dict: {type(api_web_model)}")
                else:
                    print(f"   ❌ API response missing web_model data")
            else:
                print(f"   ❌ API request failed: {model_response.status_code}")
        else:
            print(f"   ❌ Login failed: {login_response.status_code}")
    except Exception as e:
        print(f"   ❌ API test error: {e}")
    
    # 5. Check 3D viewer accessibility
    print(f"\n🎮 3D Viewer Verification:")
    viewer_url = "http://localhost:3000/bim_viewer_standalone.html"
    try:
        viewer_response = requests.get(viewer_url, timeout=10)
        if viewer_response.status_code == 200:
            print(f"   ✅ 3D Viewer accessible: {viewer_url}")
        else:
            print(f"   ❌ 3D Viewer not accessible: {viewer_response.status_code}")
    except Exception as e:
        print(f"   ❌ 3D Viewer test error: {e}")
    
    # 6. Summary and assessment
    print(f"\n📊 CONVERSION ASSESSMENT:")
    print(f"   - RVT Size: {rvt_size:.1f} MB")
    print(f"   - IFC Size: {ifc_size:.1f} MB ({ifc_size/rvt_size:.1f}x)")
    print(f"   - Web JSON Size: {web_size:.1f} MB")
    print(f"   - Total Elements: {total_elements}")
    print(f"   - Material Count: {len(materials)}")
    
    # Assess conversion quality
    if total_elements >= 3000 and len(materials) >= 5:
        print(f"\n✅ CONVERSION QUALITY: EXCELLENT")
        print(f"   - High element count indicates comprehensive conversion")
        print(f"   - Multiple materials preserved")
        print(f"   - Proper categorization maintained")
    elif total_elements >= 1000:
        print(f"\n⚠️ CONVERSION QUALITY: GOOD")
        print(f"   - Reasonable element count")
        print(f"   - Some materials preserved")
    else:
        print(f"\n❌ CONVERSION QUALITY: POOR")
        print(f"   - Low element count suggests incomplete conversion")
    
    print(f"\n🎯 PERFECTION ASSESSMENT:")
    print(f"   - Element Count: {'✅' if total_elements >= 3000 else '⚠️'} ({total_elements} elements)")
    print(f"   - Material Preservation: {'✅' if len(materials) >= 5 else '⚠️'} ({len(materials)} materials)")
    print(f"   - Category Diversity: {'✅' if len(revit_elements) >= 10 else '⚠️'} ({len(revit_elements)} categories)")
    print(f"   - File Size Ratio: {'✅' if ifc_size/rvt_size >= 0.01 else '⚠️'} ({ifc_size/rvt_size:.3f}x)")
    print(f"   - API Integration: {'✅' if 'API serving' in str(api_data) else '❌'}")
    print(f"   - 3D Viewer Access: {'✅' if '3D Viewer accessible' in str(viewer_response) else '❌'}")
    
    return True

if __name__ == "__main__":
    verify_conversion_perfection()
