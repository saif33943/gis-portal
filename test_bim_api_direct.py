#!/usr/bin/env python3
"""
Test BIM API Directly
"""

import requests
import json

def test_bim_api():
    """Test BIM API endpoints directly"""
    base_url = "http://localhost:8000"
    
    # First authenticate
    print("🔐 Authenticating...")
    login_data = {
        "username": "admin",
        "password": "admin123"
    }
    
    try:
        response = requests.post(f"{base_url}/login", json=login_data)
        if response.status_code == 200:
            data = response.json()
            token = data.get("access_token")
            headers = {"Authorization": f"Bearer {token}"}
            print("✅ Authentication successful")
        else:
            print(f"❌ Authentication failed: {response.status_code}")
            return
    except Exception as e:
        print(f"❌ Authentication error: {e}")
        return
    
    # Test BIM endpoints
    endpoints = [
        ("/api/bim/models", "GET"),
        ("/api/bim/models/bim_test_001", "GET"),
        ("/api/bim/models/bim_test_001/rooms", "GET"),
        ("/api/bim/viewer", "GET"),
    ]
    
    for endpoint, method in endpoints:
        print(f"\n🔍 Testing {method} {endpoint}")
        try:
            if method == "GET":
                response = requests.get(f"{base_url}{endpoint}", headers=headers)
            else:
                response = requests.post(f"{base_url}{endpoint}", headers=headers)
            
            print(f"   Status: {response.status_code}")
            if response.status_code == 200:
                try:
                    data = response.json()
                    print(f"   Response: {json.dumps(data, indent=2)[:200]}...")
                except:
                    print(f"   Response: {response.text[:200]}...")
            else:
                print(f"   Error: {response.text}")
                
        except Exception as e:
            print(f"   Exception: {e}")

if __name__ == "__main__":
    test_bim_api()
