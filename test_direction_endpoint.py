#!/usr/bin/env python3
"""
Test Direction Endpoint
Check if the direction endpoint now returns correct results
"""

import requests
import json

def test_direction_endpoint():
    """Test the direction endpoint"""
    print("🔍 Testing Direction Endpoint")
    print("=" * 40)
    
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
    
    # Test the direction endpoint with "jaagmeent 173"
    print(f"\n🧪 Testing /direction-search with 'jaagmeent 173'...")
    
    try:
        response = requests.post("http://localhost:8000/direction-search", 
                               json={"query": "jaagmeent 173"}, 
                               headers=headers, 
                               timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            result_count = len(data.get('features', []))
            search_type = data.get('search_type', 'unknown')
            
            print(f"   📊 Results: {result_count}")
            print(f"   🎯 Search Type: {search_type}")
            
            if result_count == 1:
                print(f"   ✅ SUCCESS: Got exactly 1 result (correct)")
                feature = data['features'][0]
                props = feature.get('properties', {})
                address = props.get('address', 'N/A')
                print(f"   📋 Address: {address}")
            elif result_count > 10:
                print(f"   ❌ PROBLEM: Got {result_count} results (should be 1)")
                print(f"   🔍 This means the endpoint is still using old logic")
            else:
                print(f"   ⚠️  UNEXPECTED: Got {result_count} results")
        else:
            print(f"   ❌ Error: HTTP {response.status_code}")
            print(f"   📝 Response: {response.text}")
            
    except Exception as e:
        print(f"   ❌ Error: {e}")
    
    # Test with a real direction query
    print(f"\n🧪 Testing /direction-search with 'north-east'...")
    
    try:
        response = requests.post("http://localhost:8000/direction-search", 
                               json={"query": "north-east"}, 
                               headers=headers, 
                               timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            result_count = len(data.get('features', []))
            search_type = data.get('search_type', 'unknown')
            
            print(f"   📊 Results: {result_count}")
            print(f"   🎯 Search Type: {search_type}")
            
            if result_count > 10:
                print(f"   ✅ SUCCESS: Got {result_count} results (expected for direction)")
            else:
                print(f"   ⚠️  UNEXPECTED: Got {result_count} results")
        else:
            print(f"   ❌ Error: HTTP {response.status_code}")
            
    except Exception as e:
        print(f"   ❌ Error: {e}")

if __name__ == "__main__":
    test_direction_endpoint()
