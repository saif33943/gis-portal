#!/usr/bin/env python3
"""
Test Server Version
Check if the server is running the updated code
"""

import requests
import json

def test_server_version():
    """Test if server is running updated code"""
    print("🔍 Testing Server Version")
    print("=" * 40)
    
    # Test if server is responding
    try:
        response = requests.get("http://localhost:8000/", timeout=5)
        print(f"✅ Server is responding (HTTP {response.status_code})")
    except Exception as e:
        print(f"❌ Server not responding: {e}")
        return
    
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
    
    # Test the real-search endpoint to see if it's working
    print(f"\n🧪 Testing /real-search endpoint...")
    
    try:
        response = requests.post("http://localhost:8000/real-search", 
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
                print(f"   ✅ SUCCESS: Smart router working correctly")
            else:
                print(f"   ❌ PROBLEM: Smart router not working")
        else:
            print(f"   ❌ Error: HTTP {response.status_code}")
            
    except Exception as e:
        print(f"   ❌ Error: {e}")
    
    # Test if the old endpoints are still using old logic
    print(f"\n🧪 Testing if old endpoints are updated...")
    
    endpoints = [
        ("/direction-search", "Direction Search"),
        ("/address-search", "Address Search"),
        ("/street-search", "Street Search"),
        ("/search", "General Search")
    ]
    
    for endpoint, name in endpoints:
        try:
            response = requests.post(f"http://localhost:8000{endpoint}", 
                                   json={"query": "jaagmeent 173"}, 
                                   headers=headers, 
                                   timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                result_count = len(data.get('features', []))
                search_type = data.get('search_type', 'unknown')
                
                print(f"   {name}: {result_count} results, type: {search_type}")
                
                if result_count == 1:
                    print(f"      ✅ UPDATED: Returns correct results")
                else:
                    print(f"      ❌ OLD LOGIC: Still returns wrong results")
            else:
                print(f"   {name}: Error HTTP {response.status_code}")
                
        except Exception as e:
            print(f"   {name}: Error - {e}")

if __name__ == "__main__":
    test_server_version()
