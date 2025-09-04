#!/usr/bin/env python3
"""
Quick Search Test for Client Showcase
Tests the search functionality to ensure it's working
"""

import requests
import json

def test_search_showcase():
    """Test search functionality for client showcase"""
    base_url = "http://localhost:3000"
    
    print("🔍 Testing Search Functionality for Client Showcase")
    print("=" * 50)
    
    # Step 1: Login
    print("\n1. 🔐 Authenticating...")
    login_data = {
        "username": "admin",
        "password": "admin123"
    }
    
    try:
        login_response = requests.post(f"{base_url}/login", json=login_data, timeout=10)
        if login_response.status_code == 200:
            token_data = login_response.json()
            auth_token = token_data.get('access_token')
            print("✅ Login successful")
            print(f"   Token: {auth_token[:20]}...")
        else:
            print(f"❌ Login failed: {login_response.status_code}")
            print(f"Response: {login_response.text}")
            return False
    except Exception as e:
        print(f"❌ Login request failed: {e}")
        return False
    
    # Step 2: Test search endpoints
    headers = {
        "Authorization": f"Bearer {auth_token}",
        "Content-Type": "application/json"
    }
    
    test_queries = [
        "jaagmeent 106",
        "almere",
        "building",
        "postal 1315"
    ]
    
    print(f"\n2. 🔍 Testing Search Queries...")
    
    for query in test_queries:
        print(f"\n   Testing: '{query}'")
        
        # Try the real-search endpoint
        try:
            search_data = {"query": query}
            response = requests.post(
                f"{base_url}/real-search", 
                json=search_data, 
                headers=headers, 
                timeout=10
            )
            
            if response.status_code == 200:
                result = response.json()
                print(f"   ✅ Search successful")
                print(f"   📊 Results: {len(result.get('features', []))} features found")
                if result.get('features'):
                    print(f"   🏠 First result: {result['features'][0].get('properties', {}).get('name', 'N/A')}")
            else:
                print(f"   ❌ Search failed: {response.status_code}")
                print(f"   📝 Response: {response.text[:100]}...")
                
        except Exception as e:
            print(f"   ❌ Search error: {e}")
    
    print(f"\n3. 🌐 Web Interface Status")
    print(f"   Main Portal: {base_url}")
    print(f"   API Server: http://localhost:8000")
    
    return True

if __name__ == "__main__":
    test_search_showcase()
