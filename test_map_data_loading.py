#!/usr/bin/env python3
"""
Test script to verify map data loading functionality
"""

import requests
import json

def test_map_data_loading():
    print("🔍 Testing Map Data Loading...")
    
    # Test login
    print("\n1. Testing login...")
    login_response = requests.post('http://localhost:3000/login', 
                                 json={'username': 'admin', 'password': 'admin123'})
    
    if login_response.status_code != 200:
        print(f"❌ Login failed: {login_response.status_code}")
        return False
    
    token = login_response.json()['access_token']
    headers = {'Authorization': f'Bearer {token}'}
    print("✅ Login successful")
    
    # Test VHE data endpoint
    print("\n2. Testing VHE data endpoint...")
    vhe_response = requests.get('http://localhost:3000/real-vhe-data', headers=headers)
    
    if vhe_response.status_code != 200:
        print(f"❌ VHE data failed: {vhe_response.status_code}")
        return False
    
    vhe_data = vhe_response.json()
    vhe_count = len(vhe_data.get('features', []))
    print(f"✅ VHE data loaded: {vhe_count} features")
    
    # Test PAND data endpoint
    print("\n3. Testing PAND data endpoint...")
    pand_response = requests.get('http://localhost:3000/real-pand-data', headers=headers)
    
    if pand_response.status_code != 200:
        print(f"❌ PAND data failed: {pand_response.status_code}")
        return False
    
    pand_data = pand_response.json()
    pand_count = len(pand_data.get('features', []))
    print(f"✅ PAND data loaded: {pand_count} features")
    
    # Test with bounds parameters (like the frontend does)
    print("\n4. Testing data with bounds parameters...")
    bounds_params = {
        'west': '5.2',
        'south': '52.3',
        'east': '5.3',
        'north': '52.4'
    }
    
    vhe_bounds_response = requests.get('http://localhost:3000/real-vhe-data', 
                                     headers=headers, params=bounds_params)
    
    if vhe_bounds_response.status_code != 200:
        print(f"❌ VHE data with bounds failed: {vhe_bounds_response.status_code}")
        return False
    
    vhe_bounds_data = vhe_bounds_response.json()
    vhe_bounds_count = len(vhe_bounds_data.get('features', []))
    print(f"✅ VHE data with bounds loaded: {vhe_bounds_count} features")
    
    # Test frontend accessibility
    print("\n5. Testing frontend accessibility...")
    frontend_response = requests.get('http://localhost:3000/')
    
    if frontend_response.status_code != 200:
        print(f"❌ Frontend not accessible: {frontend_response.status_code}")
        return False
    
    frontend_content = frontend_response.text
    
    # Check if the corrected endpoint URLs are in the frontend
    if '/real-vhe-data' in frontend_content and '/real-pand-data' in frontend_content:
        print("✅ Frontend contains corrected endpoint URLs")
    else:
        print("❌ Frontend still contains incorrect endpoint URLs")
        return False
    
    print("\n🎉 All tests passed! Map data loading should now work correctly.")
    print(f"\n📊 Summary:")
    print(f"   - VHE features: {vhe_count}")
    print(f"   - PAND features: {pand_count}")
    print(f"   - VHE features in bounds: {vhe_bounds_count}")
    
    return True

if __name__ == "__main__":
    try:
        success = test_map_data_loading()
        if success:
            print("\n✅ Map data loading is now working correctly!")
            print("🌐 You should now see VHE and PAND data on the map at localhost:3000")
        else:
            print("\n❌ Map data loading still has issues")
    except Exception as e:
        print(f"\n❌ Test failed with error: {e}")
