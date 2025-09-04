#!/usr/bin/env python3
"""
Test the /api/real-search endpoint that the frontend actually calls
"""

import requests
import json

def test_api_endpoint():
    """Test the /api/real-search endpoint"""
    base_url = "http://localhost:3000"
    
    print("🔍 Testing /api/real-search Endpoint (Frontend Call)")
    print("=" * 60)
    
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
    
    # Step 2: Test the /api/real-search endpoint
    headers = {
        "Authorization": f"Bearer {auth_token}",
        "Content-Type": "application/json"
    }
    
    test_queries = [
        "jaagmeent 106",
        "almere",
        "building"
    ]
    
    print(f"\n2. 🔍 Testing /api/real-search Endpoint...")
    print("   This is what the frontend actually calls!")
    
    for query in test_queries:
        print(f"\n   Testing: '{query}'")
        
        try:
            search_data = {"query": query}
            response = requests.post(
                f"{base_url}/api/real-search",  # This is what the frontend calls!
                json=search_data, 
                headers=headers, 
                timeout=10
            )
            
            if response.status_code == 200:
                result = response.json()
                result_count = len(result.get('features', []))
                search_type = result.get('search_type', 'unknown')
                
                print(f"      ✅ Search successful")
                print(f"      📊 Results: {result_count} features found")
                print(f"      🎯 Search Type: {search_type}")
                
                if result_count > 0:
                    first_result = result['features'][0].get('properties', {})
                    print(f"      🏠 First result: {first_result.get('name', first_result.get('pand_id', first_result.get('vhe_id', 'N/A')))}")
                
            else:
                print(f"      ❌ Search failed: {response.status_code}")
                print(f"      📝 Response: {response.text[:100]}...")
                
        except Exception as e:
            print(f"      ❌ Search error: {e}")
    
    print(f"\n3. 🌐 Web Interface Status")
    print(f"   Main Portal: {base_url}")
    print(f"   API Server: http://localhost:8000")
    
    return True

if __name__ == "__main__":
    test_api_endpoint()
