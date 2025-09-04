#!/usr/bin/env python3
"""
Test Smart Search Router
Tests the new smart search router that identifies search types and routes to appropriate endpoints
"""

import requests
import json

def test_smart_search_router():
    """Test the smart search router with different query types"""
    print("🧠 Testing Smart Search Router")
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
    
    # Test cases with expected search types
    test_cases = [
        ("Jaagmeent 177", "exact_address", "Should route to exact address search"),
        ("north", "directional", "Should route to directional search"),
        ("1132AB", "postal_code", "Should route to postal code search"),
        ("0034100000093107", "id_search", "Should route to ID search"),
        ("gebouw", "building_type", "Should route to building type search"),
        ("complex 1132", "neighborhood", "Should route to neighborhood search"),
        ("jaagmeent", "street_name", "Should route to street name search"),
        ("pand", "general", "Should route to general search"),
    ]
    
    print(f"\n🧪 Testing Smart Search Router:")
    print("-" * 60)
    
    for query, expected_type, description in test_cases:
        print(f"\n🔍 Testing: '{query}'")
        print(f"   Expected: {expected_type}")
        print(f"   Description: {description}")
        
        try:
            response = requests.post("http://localhost:8000/real-search", 
                                   json={"query": query}, 
                                   headers=headers, 
                                   timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                actual_type = data.get('search_type', 'unknown')
                result_count = len(data.get('features', []))
                
                # Check if search type matches expectation
                if actual_type == expected_type:
                    print(f"   ✅ Search Type: {actual_type} (Correct)")
                else:
                    print(f"   ❌ Search Type: {actual_type} (Expected: {expected_type})")
                
                print(f"   📊 Results: {result_count}")
                
                # Show sample results
                if data.get('features'):
                    print(f"   📋 Sample results:")
                    for i, feature in enumerate(data['features'][:3]):
                        props = feature.get('properties', {})
                        if actual_type == 'exact_address':
                            address = props.get('address', 'N/A')
                            print(f"      {i+1}. {address}")
                        elif actual_type == 'directional':
                            direction = props.get('direction', 'N/A')
                            distance = props.get('distance', 'N/A')
                            print(f"      {i+1}. Direction: {direction}, Distance: {distance}m")
                        elif actual_type == 'street_name':
                            address = props.get('address', 'N/A')
                            print(f"      {i+1}. {address}")
                        else:
                            name = props.get('name', props.get('pand_id', 'N/A'))
                            print(f"      {i+1}. {name}")
            else:
                print(f"   ❌ Error: HTTP {response.status_code}")
                
        except Exception as e:
            print(f"   ❌ Error: {e}")
    
    print(f"\n🎯 Performance Test:")
    print("-" * 60)
    
    # Test performance with different query types
    performance_tests = [
        ("Jaagmeent 177", "Exact Address"),
        ("north", "Directional"),
        ("gebouw", "Building Type"),
        ("jaagmeent", "Street Name"),
    ]
    
    for query, test_name in performance_tests:
        print(f"\n⏱️  Testing {test_name}: '{query}'")
        
        try:
            import time
            start_time = time.time()
            
            response = requests.post("http://localhost:8000/real-search", 
                                   json={"query": query}, 
                                   headers=headers, 
                                   timeout=10)
            
            end_time = time.time()
            response_time = (end_time - start_time) * 1000  # Convert to milliseconds
            
            if response.status_code == 200:
                data = response.json()
                result_count = len(data.get('features', []))
                search_type = data.get('search_type', 'unknown')
                
                print(f"   ⏱️  Response Time: {response_time:.1f}ms")
                print(f"   📊 Results: {result_count}")
                print(f"   🎯 Search Type: {search_type}")
                
                # Performance assessment
                if response_time < 100:
                    print(f"   ✅ Fast (< 100ms)")
                elif response_time < 500:
                    print(f"   ⚡ Good (< 500ms)")
                else:
                    print(f"   ⚠️  Slow (> 500ms)")
            else:
                print(f"   ❌ Error: HTTP {response.status_code}")
                
        except Exception as e:
            print(f"   ❌ Error: {e}")

if __name__ == "__main__":
    test_smart_search_router()
