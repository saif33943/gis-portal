#!/usr/bin/env python3
"""
Test PAND and VBO endpoints directly
"""

import requests
import json

def test_direct_endpoints():
    print("🔍 Testing Direct Endpoints")
    print("=" * 50)
    
    # Login
    login_data = {
        "username": "admin",
        "password": "admin123"
    }
    
    try:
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
    
    # Test PAND endpoint
    print("\n🌊 Testing PAND (Flood Areas) Endpoint:")
    try:
        response = requests.get("http://localhost:8000/pand-gebieden", headers=headers)
        if response.status_code == 200:
            data = response.json()
            print(f"   ✅ Status: {response.status_code}")
            print(f"   📊 Features: {len(data.get('features', []))}")
            if data.get('features'):
                print(f"   📍 Sample: {data['features'][0]['properties']}")
        else:
            print(f"   ❌ Status: {response.status_code}")
            print(f"   📄 Response: {response.text}")
    except Exception as e:
        print(f"   ❌ Error: {e}")
    
    # Test VBO endpoint
    print("\n🏠 Testing VBO (Residential Objects) Endpoint:")
    try:
        response = requests.get("http://localhost:8000/vbo-objects", headers=headers)
        if response.status_code == 200:
            data = response.json()
            print(f"   ✅ Status: {response.status_code}")
            print(f"   📊 Features: {len(data.get('features', []))}")
            if data.get('features'):
                print(f"   📍 Sample: {data['features'][0]['properties']}")
        else:
            print(f"   ❌ Status: {response.status_code}")
            print(f"   📄 Response: {response.text}")
    except Exception as e:
        print(f"   ❌ Error: {e}")

if __name__ == "__main__":
    test_direct_endpoints()
