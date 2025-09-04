#!/usr/bin/env python3
"""
Test All Search Endpoints
Check all search endpoints to see which one returns 244 results for "jaagmeent 15"
"""

import requests
import json

def test_all_endpoints():
    """Test all search endpoints with 'jaagmeent 15'"""
    print("🔍 Testing All Search Endpoints")
    print("=" * 60)
    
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
    
    # Test query
    query = "jaagmeent 15"
    
    # List of all search endpoints to test
    endpoints = [
        ("/real-search", "POST"),
        ("/search", "POST"),
        ("/address-search", "POST"),
        ("/street-search", "POST"),
        ("/direction-search", "POST"),
        ("/postal-search", "POST"),
        ("/neighborhood-search", "POST"),
    ]
    
    print(f"\n🧪 Testing query: '{query}'")
    print("-" * 60)
    
    for endpoint, method in endpoints:
        print(f"\n🔍 Testing {method} {endpoint}")
        
        try:
            if method == "POST":
                response = requests.post(f"http://localhost:8000{endpoint}", 
                                       json={"query": query}, 
                                       headers=headers, 
                                       timeout=10)
            else:
                response = requests.get(f"http://localhost:8000{endpoint}?query={query}", 
                                      headers=headers, 
                                      timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                result_count = len(data.get('features', []))
                search_type = data.get('search_type', 'unknown')
                
                print(f"   ✅ Status: {response.status_code}")
                print(f"   📊 Results: {result_count}")
                print(f"   🎯 Search Type: {search_type}")
                
                # Highlight problematic results
                if result_count > 10:
                    print(f"   ⚠️  WARNING: High result count ({result_count})")
                    
                    # Show sample results
                    if data.get('features'):
                        print(f"   📋 Sample results:")
                        for i, feature in enumerate(data['features'][:3]):
                            props = feature.get('properties', {})
                            address = props.get('address', props.get('name', 'N/A'))
                            print(f"      {i+1}. {address}")
                
            else:
                print(f"   ❌ Status: {response.status_code}")
                print(f"   📝 Response: {response.text[:100]}...")
                
        except Exception as e:
            print(f"   ❌ Error: {e}")

if __name__ == "__main__":
    test_all_endpoints()
