#!/usr/bin/env python3
"""
Test script for the enhanced API endpoints
"""

import requests
import json

def test_enhanced_api():
    """Test the enhanced API endpoints"""
    print("🧪 Testing Enhanced API Endpoints...")
    
    base_url = "http://localhost:8000"
    
    # Test login first
    print("\n🔐 Testing login...")
    login_data = {
        "username": "admin",
        "password": "admin123"
    }
    
    try:
        response = requests.post(f"{base_url}/login", json=login_data)
        if response.status_code == 200:
            token_data = response.json()
            auth_token = token_data["access_token"]
            print("✅ Login successful")
        else:
            print(f"❌ Login failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Login error: {e}")
        return False
    
    # Test enhanced VHE data endpoint
    print("\n📊 Testing enhanced VHE data endpoint...")
    try:
        headers = {"Authorization": f"Bearer {auth_token}"}
        response = requests.get(f"{base_url}/api/enhanced/vhe-data", headers=headers)
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ VHE data loaded successfully")
            print(f"   📊 Total VHE units: {data['count']}")
            print(f"   🎨 3D models available: {data['3d_models_count']}")
            
            # Show sample VHE data
            if data['data']['features']:
                sample_vhe = data['data']['features'][0]
                print(f"   📋 Sample VHE: {sample_vhe['properties']['vhe_id']}")
                print(f"      Address: {sample_vhe['properties']['address']}")
                print(f"      Has 3D model: {sample_vhe['properties']['has_3d_model']}")
        else:
            print(f"❌ VHE data failed: {response.status_code}")
            print(f"   Response: {response.text}")
    except Exception as e:
        print(f"❌ VHE data error: {e}")
    
    # Test enhanced PAND data endpoint
    print("\n🏗️ Testing enhanced PAND data endpoint...")
    try:
        response = requests.get(f"{base_url}/api/enhanced/pand-data", headers=headers)
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ PAND data loaded successfully")
            print(f"   📊 Total PAND buildings: {data['count']}")
            print(f"   🎨 3D models available: {data['3d_models_count']}")
        else:
            print(f"❌ PAND data failed: {response.status_code}")
            print(f"   Response: {response.text}")
    except Exception as e:
        print(f"❌ PAND data error: {e}")
    
    # Test 3D models endpoint
    print("\n🎨 Testing 3D models endpoint...")
    try:
        response = requests.get(f"{base_url}/api/enhanced/3d-models", headers=headers)
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ 3D models data loaded successfully")
            print(f"   🏠 VHE 3D models: {data['total_vhe_models']}")
            print(f"   🏗️ PAND 3D models: {data['total_pand_models']}")
            print(f"   🏘️ Bouwblok 3D models: {data['total_bouwblok_models']}")
            print(f"   🏢 Complex 3D models: {data['total_complex_models']}")
            
            # Show sample 3D model data
            if data['data']['vhe_models']:
                sample_model = data['data']['vhe_models'][0]
                print(f"   📋 Sample 3D model: {sample_model['id']}")
                print(f"      Address: {sample_model['address']}")
                print(f"      GLB file: {sample_model['glb_data']['file_path']}")
        else:
            print(f"❌ 3D models failed: {response.status_code}")
            print(f"   Response: {response.text}")
    except Exception as e:
        print(f"❌ 3D models error: {e}")
    
    # Test VHE details endpoint
    print("\n📋 Testing VHE details endpoint...")
    try:
        # Get a sample VHE ID from the VHE data
        vhe_response = requests.get(f"{base_url}/api/enhanced/vhe-data", headers=headers)
        if vhe_response.status_code == 200:
            vhe_data = vhe_response.json()
            if vhe_data['data']['features']:
                sample_vhe_id = vhe_data['data']['features'][0]['properties']['vhe_id']
                
                response = requests.get(f"{base_url}/api/enhanced/vhe/{sample_vhe_id}", headers=headers)
                
                if response.status_code == 200:
                    data = response.json()
                    print(f"✅ VHE details loaded successfully")
                    print(f"   📋 VHE ID: {data['vhe']['vhe_id']}")
                    print(f"   🏠 Address: {data['vhe']['address']['straatnaam']} {data['vhe']['address']['huisnummer']}")
                    print(f"   🏗️ PAND ID: {data['vhe']['pand_id']}")
                    print(f"   🏘️ Bouwblok: {data['vhe']['bouwblok']}")
                    print(f"   🏢 Complex: {data['vhe']['complex']}")
                    print(f"   🎨 Has 3D model: {data['vhe']['has_3d_model']}")
                else:
                    print(f"❌ VHE details failed: {response.status_code}")
            else:
                print("❌ No VHE data available for testing details")
        else:
            print("❌ Could not get VHE data for testing details")
    except Exception as e:
        print(f"❌ VHE details error: {e}")
    
    print("\n✅ Enhanced API testing completed!")
    return True

if __name__ == "__main__":
    test_enhanced_api()
