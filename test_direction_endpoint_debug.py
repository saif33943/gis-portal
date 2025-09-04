#!/usr/bin/env python3
"""
Test direction-search endpoint to see if debug prints appear
"""

import requests
import json

def test_direction_endpoint():
    """Test the direction-search endpoint"""
    
    # Login to get token
    print("🔐 Logging in...")
    login_response = requests.post("http://localhost:8000/login", 
                                 json={"username": "admin", "password": "admin123"})
    
    if login_response.status_code != 200:
        print("❌ Failed to login")
        return
    
    token = login_response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    print("✅ Login successful")
    
    # Test direction-search endpoint
    print("\n🔍 Testing direction-search endpoint with ID query...")
    response = requests.post("http://localhost:8000/direction-search", 
                           json={"query": "12345"}, 
                           headers=headers)
    
    if response.status_code == 200:
        data = response.json()
        result_count = len(data.get('features', []))
        search_type = data.get('search_type', 'unknown')
        
        print(f"✅ Response received:")
        print(f"   Result count: {result_count}")
        print(f"   Search type: {search_type}")
        print(f"   Response time: {response.elapsed.total_seconds() * 1000:.1f}ms")
        
        if result_count == 0:
            print("❌ No results found - this indicates the endpoint is not using the updated code")
        else:
            print("✅ Results found - endpoint is working correctly")
    else:
        print(f"❌ HTTP {response.status_code}: {response.text}")

if __name__ == "__main__":
    test_direction_endpoint()

