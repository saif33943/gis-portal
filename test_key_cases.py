#!/usr/bin/env python3
"""
Test Key Cases
Quick test of the key cases that were failing
"""

import requests
import json

def test_key_cases():
    """Test key cases that were failing"""
    print("🔍 Testing Key Cases")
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
    
    # Test key cases
    test_cases = [
        ("jaagmeent", "street_name", "Street name only"),
        ("jaagmeent 177", "exact_address", "Exact address"),
        ("jaagmeent 15", "exact_address", "Exact address"),
        ("jaagmeent 25 north", "directional", "Address with direction"),
        ("north", "directional", "Pure direction"),
    ]
    
    for query, expected_type, description in test_cases:
        print(f"\n🔍 Testing: '{query}'")
        print(f"   📝 Description: {description}")
        print(f"   🎯 Expected: {expected_type}")
        
        try:
            response = requests.post("http://localhost:8000/real-search", 
                                   json={"query": query}, 
                                   headers=headers, 
                                   timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                actual_type = data.get('search_type', 'unknown')
                actual_count = len(data.get('features', []))
                
                print(f"   ✅ Status: {response.status_code}")
                print(f"   🎯 Actual Type: {actual_type}")
                print(f"   📊 Actual Results: {actual_count}")
                
                if actual_type == expected_type:
                    print(f"   ✅ PASS: Type is correct")
                else:
                    print(f"   ❌ FAIL: Expected {expected_type}, Got {actual_type}")
                
            else:
                print(f"   ❌ Error: HTTP {response.status_code}")
                
        except Exception as e:
            print(f"   ❌ Error: {e}")

if __name__ == "__main__":
    test_key_cases()
