#!/usr/bin/env python3
"""
Test Specific Fixes
Test the specific cases that were failing in the comprehensive test
"""

import requests
import json

def test_specific_fixes():
    """Test the specific cases that were failing"""
    print("🔍 Testing Specific Fixes")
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
    
    # Test the specific failing cases
    test_cases = [
        ("jaagmeent 15 gebouw", "building_type", "Address with building keyword"),
        ("jaagmeent 25 north", "directional", "Address with direction keyword"),
        ("jaagmeent 177a", "street_name", "Address with letter suffix"),
        ("jaagmeent 177-179", "street_name", "Address range"),
        ("jaagmeent 177b", "street_name", "Address with letter suffix"),
        ("15", "id_search", "House number only"),
    ]
    
    print(f"\n🧪 Testing {len(test_cases)} specific cases...")
    print("-" * 60)
    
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
                
                # Show sample results
                if data.get('features'):
                    print(f"   📋 Sample results:")
                    for i, feature in enumerate(data['features'][:2]):
                        props = feature.get('properties', {})
                        if expected_type == 'exact_address':
                            address = props.get('address', 'N/A')
                            print(f"      {i+1}. {address}")
                        else:
                            name = props.get('name', props.get('pand_id', props.get('vhe_id', 'N/A')))
                            print(f"      {i+1}. {name}")
                
            else:
                print(f"   ❌ Error: HTTP {response.status_code}")
                
        except Exception as e:
            print(f"   ❌ Error: {e}")

if __name__ == "__main__":
    test_specific_fixes()
