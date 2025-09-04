#!/usr/bin/env python3
"""
Test Jaagmeent 173
Check if "jaagmeent 173" is still returning 244 results
"""

import requests
import json

def test_jaagmeent_173():
    """Test the specific case of 'jaagmeent 173' search"""
    print("🔍 Testing 'jaagmeent 173' Search")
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
    
    # Test the problematic query
    query = "jaagmeent 173"
    print(f"\n🧪 Testing: '{query}'")
    
    try:
        response = requests.post("http://localhost:8000/real-search", 
                               json={"query": query}, 
                               headers=headers, 
                               timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            search_type = data.get('search_type', 'unknown')
            result_count = len(data.get('features', []))
            
            print(f"   🎯 Search Type: {search_type}")
            print(f"   📊 Results: {result_count}")
            
            # Check if this is the problematic case
            if result_count > 10:
                print(f"   ⚠️  PROBLEM: Expected ~1 result, got {result_count}")
                
                # Analyze what's in the results
                print(f"   🔍 Analyzing results...")
                address_counts = {}
                for feature in data['features']:
                    props = feature.get('properties', {})
                    address = props.get('address', 'No Address')
                    address_counts[address] = address_counts.get(address, 0) + 1
                
                print(f"   📊 Address breakdown (top 10):")
                for address, count in sorted(address_counts.items(), key=lambda x: x[1], reverse=True)[:10]:
                    print(f"      {address}: {count}")
            else:
                print(f"   ✅ SUCCESS: Got {result_count} results (expected ~1)")
                
                # Show sample results
                if data.get('features'):
                    print(f"   📋 Sample results:")
                    for i, feature in enumerate(data['features'][:3]):
                        props = feature.get('properties', {})
                        address = props.get('address', 'N/A')
                        print(f"      {i+1}. {address}")
                
        else:
            print(f"   ❌ Error: HTTP {response.status_code}")
            
    except Exception as e:
        print(f"   ❌ Error: {e}")

if __name__ == "__main__":
    test_jaagmeent_173()
