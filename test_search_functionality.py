#!/usr/bin/env python3
"""
Test search functionality to see what's happening
"""

import requests
import json

def test_search():
    print("🔍 Testing Search Functionality")
    print("=" * 50)
    
    # First, login to get a token
    login_data = {
        "username": "admin",
        "password": "admin123"
    }
    
    try:
        # Login
        response = requests.post("http://localhost:8000/login", json=login_data)
        if response.status_code == 200:
            token = response.json()["access_token"]
            headers = {"Authorization": f"Bearer {token}"}
            print("✅ Login successful")
        else:
            print(f"❌ Login failed: {response.status_code}")
            return
    except Exception as e:
        print(f"❌ Login error: {e}")
        return
    
    # Test search queries
    test_queries = [
        "parks near Almere",
        "flood risk areas",
        "energy efficient buildings",
        "pand gebied near Almere",
        "vbo objects in Almere"
    ]
    
    for query in test_queries:
        print(f"\n🔍 Testing: '{query}'")
        
        try:
            search_data = {"query": query}
            response = requests.post("http://localhost:8000/search", json=search_data, headers=headers)
            
            if response.status_code == 200:
                data = response.json()
                print(f"   ✅ Status: {response.status_code}")
                print(f"   📊 Response size: {len(response.content)} bytes")
                print(f"   🎯 Parsed: {data.get('parsed', {})}")
                print(f"   📍 Features: {len(data.get('features', []))}")
                
                if data.get('features'):
                    print(f"   📍 Sample: {data['features'][0]['properties']}")
                else:
                    print(f"   📍 No features found")
            else:
                print(f"   ❌ Status: {response.status_code}")
                print(f"   📄 Response: {response.text}")
                
        except Exception as e:
            print(f"   ❌ Error: {e}")

if __name__ == "__main__":
    test_search()
