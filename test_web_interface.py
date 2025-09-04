#!/usr/bin/env python3
"""
Test the Web Interface Search Functionality
Tests the actual endpoints that the frontend now calls
"""

import requests
import json

def test_web_interface():
    """Test web interface search functionality"""
    base_url = "http://localhost:3000"
    
    print("🌐 Testing Web Interface Search Functionality")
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
    
    # Step 2: Test all the endpoints the frontend now calls
    headers = {
        "Authorization": f"Bearer {auth_token}",
        "Content-Type": "application/json"
    }
    
    print(f"\n2. 🔍 Testing Frontend Search Endpoints...")
    
    # Test the main search endpoint
    print(f"\n   Testing: Main Search Endpoint")
    try:
        search_data = {"query": "jaagmeent 106"}
        response = requests.post(
            f"{base_url}/api/real-search", 
            json=search_data, 
            headers=headers, 
            timeout=10
        )
        
        if response.status_code == 200:
            result = response.json()
            result_count = len(result.get('features', []))
            print(f"      ✅ Main search working: {result_count} results")
        else:
            print(f"      ❌ Main search failed: {response.status_code}")
            
    except Exception as e:
        print(f"      ❌ Main search error: {e}")
    
    # Test fallback search endpoint
    print(f"\n   Testing: Fallback Search Endpoint")
    try:
        search_data = {"query": "almere"}
        response = requests.post(
            f"{base_url}/api/search", 
            json=search_data, 
            headers=headers, 
            timeout=10
        )
        
        if response.status_code == 200:
            result = response.json()
            result_count = len(result.get('features', []))
            print(f"      ✅ Fallback search working: {result_count} results")
        else:
            print(f"      ❌ Fallback search failed: {response.status_code}")
            
    except Exception as e:
        print(f"      ❌ Fallback search error: {e}")
    
    # Test data loading endpoints
    print(f"\n   Testing: Data Loading Endpoints")
    
    endpoints = [
        "/api/pand-gebieden",
        "/api/vbo-objects", 
        "/api/real-pand-data",
        "/api/real-vhe-data"
    ]
    
    for endpoint in endpoints:
        try:
            response = requests.get(f"{base_url}{endpoint}", headers=headers, timeout=10)
            if response.status_code == 200:
                print(f"      ✅ {endpoint}: Working")
            else:
                print(f"      ❌ {endpoint}: Failed ({response.status_code})")
        except Exception as e:
            print(f"      ❌ {endpoint}: Error - {e}")
    
    print(f"\n3. 🌐 Web Interface Status")
    print(f"   Main Portal: {base_url}")
    print(f"   API Server: http://localhost:8000")
    
    return True

if __name__ == "__main__":
    test_web_interface()
