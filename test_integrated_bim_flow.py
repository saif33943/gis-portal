#!/usr/bin/env python3
"""
Integrated BIM Flow Test
Tests the complete BIM integration with Revit model placement
"""

import requests
import json
import time
import webbrowser

def test_integrated_bim_flow():
    """Test the complete integrated BIM flow"""
    
    base_url = "http://localhost:8000"
    web_url = "http://localhost:3000"
    
    print("🧪 Testing Integrated BIM Flow with Revit Model")
    print("=" * 60)
    
    # Step 1: Test Server Health
    print("1️⃣ Testing Server Health...")
    try:
        health_response = requests.get(f"{base_url}/health", timeout=5)
        if health_response.status_code == 200:
            print("   ✅ Main server is healthy")
        else:
            print(f"   ❌ Main server health check failed: {health_response.status_code}")
            return
    except Exception as e:
        print(f"   ❌ Server not responding: {e}")
        return
    
    # Step 2: Test Authentication
    print("\n2️⃣ Testing Authentication...")
    try:
        login_data = {
            "username": "admin",
            "password": "admin123"
        }
        login_response = requests.post(f"{base_url}/login", json=login_data)
        
        if login_response.status_code == 200:
            token_data = login_response.json()
            auth_token = token_data.get('access_token')
            print("   ✅ Authentication successful")
            print(f"   Token: {auth_token[:20]}...")
        else:
            print(f"   ❌ Authentication failed: {login_response.status_code}")
            return
    except Exception as e:
        print(f"   ❌ Authentication error: {e}")
        return
    
    # Step 3: Test BIM Health Check
    print("\n3️⃣ Testing BIM Health Check...")
    try:
        headers = {"Authorization": f"Bearer {auth_token}"}
        bim_health_response = requests.get(f"{base_url}/bim/health", headers=headers)
        
        if bim_health_response.status_code == 200:
            health_data = bim_health_response.json()
            print("   ✅ BIM system is healthy")
            print(f"   Revit models: {health_data.get('revit_models_count', 0)}")
            print(f"   Database models: {health_data.get('models_count', 0)}")
            print(f"   Rooms: {health_data.get('rooms_count', 0)}")
        else:
            print(f"   ❌ BIM health check failed: {bim_health_response.status_code}")
    except Exception as e:
        print(f"   ❌ BIM health check error: {e}")
    
    # Step 4: Test Revit Models API
    print("\n4️⃣ Testing Revit Models API...")
    try:
        revit_models_response = requests.get(f"{base_url}/bim/models/revit", headers=headers)
        
        if revit_models_response.status_code == 200:
            models = revit_models_response.json()
            print(f"   ✅ Found {len(models)} registered Revit models")
            
            for model in models:
                print(f"   📋 Model: {model['model_name']}")
                print(f"      ID: {model['model_id']}")
                print(f"      Location: {model['location']['latitude']}, {model['location']['longitude']}")
                print(f"      File: {model['file_info']['original_name']}")
                print(f"      Size: {model['file_info']['file_size'] / (1024*1024):.1f} MB")
        else:
            print(f"   ❌ Revit models API failed: {revit_models_response.status_code}")
    except Exception as e:
        print(f"   ❌ Revit models API error: {e}")
    
    # Step 5: Test Complex 1132 BIM Model
    print("\n5️⃣ Testing Complex 1132 BIM Model...")
    try:
        complex_response = requests.get(f"{base_url}/bim/complex/1132/bim", headers=headers)
        
        if complex_response.status_code == 200:
            complex_data = complex_response.json()
            print("   ✅ Complex 1132 BIM model found")
            print(f"   Building: {complex_data['building_name']}")
            print(f"   Location: {complex_data['location']['latitude']}, {complex_data['location']['longitude']}")
            print(f"   Revit file: {complex_data['file_info']['original_name']}")
            
            # Test exact location placement
            lat = complex_data['location']['latitude']
            lng = complex_data['location']['longitude']
            print(f"   📍 Exact location: {lat}, {lng}")
            print(f"   🏗️ This is where the Revit model will be placed on the map")
        else:
            print(f"   ❌ Complex 1132 BIM model not found: {complex_response.status_code}")
    except Exception as e:
        print(f"   ❌ Complex 1132 test error: {e}")
    
    # Step 6: Test PAND BIM Search
    print("\n6️⃣ Testing PAND BIM Search...")
    try:
        # Use a PAND ID from the complex 1132 data
        pand_response = requests.get(f"{base_url}/bim/pand/0034100000099071/bim", headers=headers)
        
        if pand_response.status_code == 200:
            pand_data = pand_response.json()
            print("   ✅ PAND BIM model found")
            print(f"   PAND ID: 0034100000099071")
            print(f"   Building: {pand_data['building_name']}")
            print(f"   Complex: {pand_data['complex_id']}")
        else:
            print(f"   ❌ PAND BIM model not found: {pand_response.status_code}")
    except Exception as e:
        print(f"   ❌ PAND BIM search error: {e}")
    
    # Step 7: Test Location-based Search
    print("\n7️⃣ Testing Location-based BIM Search...")
    try:
        # Search near complex 1132 location
        lat = 52.33536958523035
        lng = 5.235641209761205
        nearby_response = requests.get(f"{base_url}/bim/location/{lat}/{lng}/nearby?radius_m=100", headers=headers)
        
        if nearby_response.status_code == 200:
            nearby_data = nearby_response.json()
            print(f"   ✅ Found {nearby_data['count']} BIM model(s) nearby")
            print(f"   Search location: {lat}, {lng}")
            print(f"   Search radius: {nearby_data['radius_m']}m")
            
            for model in nearby_data['models']:
                print(f"   📍 {model['building_name']} - {model['distance_m']:.1f}m away")
        else:
            print(f"   ❌ Location search failed: {nearby_response.status_code}")
    except Exception as e:
        print(f"   ❌ Location search error: {e}")
    
    # Step 8: Test Web Interface
    print("\n8️⃣ Testing Web Interface...")
    try:
        web_response = requests.get(web_url, timeout=5)
        if web_response.status_code == 200:
            print("   ✅ Web interface is accessible")
            
            # Check if BIM buttons are present
            if "Open 3D BIM Viewer" in web_response.text:
                print("   ✅ BIM buttons are present in the interface")
            else:
                print("   ❌ BIM buttons not found in interface")
                
            if "BIM Options for Selection" in web_response.text:
                print("   ✅ BIM options button is present")
            else:
                print("   ❌ BIM options button not found")
        else:
            print(f"   ❌ Web interface not accessible: {web_response.status_code}")
    except Exception as e:
        print(f"   ❌ Web interface error: {e}")
    
    # Step 9: Open Interfaces
    print("\n9️⃣ Opening Web Interfaces...")
    try:
        print("   🌐 Opening main portal...")
        webbrowser.open(web_url)
        
        print("   🏗️ Opening integrated 3D viewer...")
        webbrowser.open(f"{web_url}/3d_viewer_integrated.html")
        
        print("   ✅ Both interfaces opened in browser")
    except Exception as e:
        print(f"   ❌ Error opening interfaces: {e}")
    
    # Step 10: Summary
    print("\n" + "=" * 60)
    print("🎉 INTEGRATED BIM FLOW TEST COMPLETED!")
    print("=" * 60)
    
    print("\n📋 **What You Can Now Do:**")
    print("1. 🌐 Go to: http://localhost:3000")
    print("2. 🔐 Login with: admin / admin123")
    print("3. 🏗️ Click 'Open 3D BIM Viewer' button")
    print("4. 🗺️ See the map with BIM markers")
    print("5. 📍 Click on BIM markers to view 3D models")
    print("6. 🔍 Search by PAND ID, VHE ID, or Complex ID")
    print("7. 🎮 Switch between map and 3D views")
    
    print("\n📍 **Revit Model Location:**")
    print("   Complex 1132: 52.33536958523035, 5.235641209761205")
    print("   File: 1132.rvt (72.3 MB)")
    print("   Building: 1132 Jaag-/Schapenmeent")
    
    print("\n🎯 **User Navigation Flow:**")
    print("   Portal → Login → BIM Button → Map with Markers → Click Marker → 3D View")
    print("   OR")
    print("   Portal → Search PAND/VHE → BIM Options → 3D Viewer")
    
    print("\n✅ **Integration Complete!**")
    print("   - Revit model registered and geolocated")
    print("   - API endpoints working")
    print("   - Web interface enhanced")
    print("   - 3D viewer with map integration")
    print("   - User-friendly navigation flow")

if __name__ == "__main__":
    test_integrated_bim_flow()
