#!/usr/bin/env python3
"""
Test Jaagmeent 15 Search
Debug why "jaagmeent 15" is returning 244 results instead of 1
"""

import requests
import json

def test_jaagmeent_15():
    """Test the specific case of 'jaagmeent 15' search"""
    print("🔍 Testing 'jaagmeent 15' Search")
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
    
    # Test different variations of the query
    test_queries = [
        "jaagmeent 15",
        "Jaagmeent 15",
        "JAAGMEENT 15",
        "jaagmeent 177",  # This should work correctly
        "Jaagmeent 177"   # This should work correctly
    ]
    
    for query in test_queries:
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
                
                # Show sample results
                if data.get('features'):
                    print(f"   📋 Sample results:")
                    for i, feature in enumerate(data['features'][:3]):
                        props = feature.get('properties', {})
                        if search_type == 'exact_address':
                            address = props.get('address', 'N/A')
                            print(f"      {i+1}. {address}")
                        else:
                            name = props.get('name', props.get('pand_id', props.get('vhe_id', 'N/A')))
                            print(f"      {i+1}. {name}")
                
                # Check if this is the problematic case
                if query.lower() == "jaagmeent 15" and result_count > 10:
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
                print(f"   ❌ Error: HTTP {response.status_code}")
                
        except Exception as e:
            print(f"   ❌ Error: {e}")

if __name__ == "__main__":
    test_jaagmeent_15()
