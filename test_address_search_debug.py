#!/usr/bin/env python3
"""
Debug Address Search Issue
"""

import requests
import json

def test_address_search_debug():
    """Test address search to understand the filtering issue"""
    print("🔍 Debugging Address Search Issue")
    print("=" * 50)
    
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
    
    # Test different search queries
    test_queries = [
        "Jaagmeent 177",
        "Jaagmeent",
        "177",
        "Jaagmeent 177 exact"
    ]
    
    print(f"\n🧪 Testing Address Search Queries:")
    print("-" * 50)
    
    for query in test_queries:
        print(f"\n🔍 Testing: '{query}'")
        
        try:
            response = requests.post("http://localhost:8000/search", 
                                   json={"query": query}, 
                                   headers=headers, 
                                   timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                features = data.get('features', [])
                count = len(features)
                
                print(f"   Results: {count}")
                
                # Show sample results
                if features:
                    print(f"   📋 Sample results:")
                    for i, feature in enumerate(features[:5]):
                        props = feature.get('properties', {})
                        address = props.get('address', 'N/A')
                        straatnaam = props.get('straatnaam', 'N/A')
                        huisnummer = props.get('huisnummer', 'N/A')
                        pand_id = props.get('pand_id', 'N/A')
                        print(f"      {i+1}. {address} (straatnaam: {straatnaam}, huisnummer: {huisnummer}, pand_id: {pand_id})")
                    
                    if count > 5:
                        print(f"      ... and {count - 5} more results")
            else:
                print(f"   Error: HTTP {response.status_code}")
                
        except Exception as e:
            print(f"   Error: {e}")
    
    # Test different search endpoints
    print(f"\n🧪 Testing Different Search Endpoints:")
    print("-" * 50)
    
    endpoints = [
        ("/search", "General Search"),
        ("/address-search", "Address Search"),
        ("/street-search", "Street Search")
    ]
    
    for endpoint, name in endpoints:
        print(f"\n🔍 Testing {name}: 'Jaagmeent 177'")
        
        try:
            response = requests.post(f"http://localhost:8000{endpoint}", 
                                   json={"query": "Jaagmeent 177"}, 
                                   headers=headers, 
                                   timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                features = data.get('features', [])
                count = len(features)
                
                print(f"   Results: {count}")
                
                # Show sample results
                if features:
                    print(f"   📋 Sample results:")
                    for i, feature in enumerate(features[:3]):
                        props = feature.get('properties', {})
                        address = props.get('address', 'N/A')
                        straatnaam = props.get('straatnaam', 'N/A')
                        huisnummer = props.get('huisnummer', 'N/A')
                        print(f"      {i+1}. {address} (straatnaam: {straatnaam}, huisnummer: {huisnummer})")
            else:
                print(f"   Error: HTTP {response.status_code}")
                
        except Exception as e:
            print(f"   Error: {e}")

if __name__ == "__main__":
    test_address_search_debug()
