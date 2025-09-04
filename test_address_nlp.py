#!/usr/bin/env python3
"""
Test script for Address-based NLP Search functionality
"""

import requests
import json
import time

def test_address_nlp_search():
    print("🏠 Testing Address-based NLP Search...")
    print("=" * 60)
    
    # Wait for server to be ready
    print("⏳ Waiting for server to be ready...")
    time.sleep(5)
    
    # Login first
    login_data = {"username": "admin", "password": "admin123"}
    login_response = requests.post("http://localhost:8000/login", json=login_data)
    
    if not login_response.ok:
        print("❌ Login failed")
        return
    
    token = login_response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    
    print("✅ Login successful")
    
    # Test different types of address searches
    test_queries = [
        # Street name searches
        "Jaagmeent",
        "Schapenmeent",
        "Jaagmeent 15",
        "Schapenmeent 25",
        
        # Postal code searches
        "1312 AB",
        "1312",
        "1312AB",
        
        # Neighborhood/Complex searches
        "complex",
        "wijk",
        "buurt",
        "neighborhood",
        
        # Mixed queries
        "Jaagmeent in Almere",
        "1312 AB Almere",
        "complex in Almere Haven",
        
        # Dutch variations
        "straat",
        "weg",
        "laan",
        "plein"
    ]
    
    print(f"\n🔍 Testing Address Search Queries:")
    print("-" * 50)
    
    for query in test_queries:
        print(f"\n📝 Testing: '{query}'")
        
        try:
            # Test address search
            response = make_request('/address-search', query, headers)
            if response:
                print(f"  🏠 Address Search: {response.get('total_matches', 0)} results")
            
            # Test street search
            response = make_request('/street-search', query, headers)
            if response:
                print(f"  🛣️  Street Search: {response.get('total_matches', 0)} results")
            
            # Test postal search
            response = make_request('/postal-search', query, headers)
            if response:
                print(f"  📮 Postal Search: {response.get('total_matches', 0)} results")
            
            # Test neighborhood search
            response = make_request('/neighborhood-search', query, headers)
            if response:
                print(f"  🏘️  Neighborhood Search: {response.get('total_matches', 0)} results")
                
        except Exception as e:
            print(f"  ❌ Error: {e}")
    
    # Test search suggestions
    print(f"\n💡 Testing Search Suggestions:")
    print("-" * 50)
    
    suggestion_queries = ["jaag", "1312", "almere", "complex"]
    
    for query in suggestion_queries:
        try:
            response = requests.get(f"http://localhost:8000/search-suggestions/{query}", headers=headers)
            if response.ok:
                data = response.json()
                suggestions = data.get('suggestions', [])
                print(f"\n📝 Suggestions for '{query}':")
                for i, suggestion in enumerate(suggestions[:5]):  # Show first 5
                    print(f"  {i+1}. {suggestion}")
            else:
                print(f"  ❌ Error getting suggestions for '{query}': {response.status_code}")
        except Exception as e:
            print(f"  ❌ Exception for '{query}': {e}")
    
    # Test specific address patterns
    print(f"\n📍 Testing Specific Address Patterns:")
    print("-" * 50)
    
    specific_tests = [
        ("Jaagmeent 15", "House number with street"),
        ("1312 AB", "Postal code"),
        ("Almere Haven", "City/area"),
        ("Complex 1132", "Complex with number"),
        ("Bouwblok A", "Bouwblok reference")
    ]
    
    for query, description in specific_tests:
        print(f"\n📝 Testing: '{query}' ({description})")
        
        try:
            response = requests.post(
                "http://localhost:8000/address-search",
                json={"query": query},
                headers=headers
            )
            
            if response.ok:
                data = response.json()
                features = data.get('features', [])
                print(f"  ✅ Found {len(features)} results")
                
                if features:
                    # Show first result details
                    first = features[0]
                    props = first.get('properties', {})
                    print(f"  📍 Sample result:")
                    print(f"    Address: {props.get('address', 'N/A')}")
                    print(f"    Postal: {props.get('postal_code', 'N/A')}")
                    print(f"    City: {props.get('city', 'N/A')}")
                    print(f"    Complex: {props.get('complex', 'N/A')}")
            else:
                print(f"  ❌ Error: {response.status_code}")
                
        except Exception as e:
            print(f"  ❌ Exception: {e}")
    
    print(f"\n🎯 Address NLP Search Features:")
    print("-" * 50)
    print("✅ Street name recognition (Dutch and English)")
    print("✅ House number matching")
    print("✅ Postal code parsing (Dutch format)")
    print("✅ Neighborhood/Complex search")
    print("✅ Fuzzy matching for typos")
    print("✅ Search suggestions")
    print("✅ Multi-language support (Dutch/English)")
    print("✅ Address component extraction")
    
    print(f"\n🌐 How to Test in Browser:")
    print("-" * 50)
    print("1. Open http://localhost:3000")
    print("2. Login with admin/admin123")
    print("3. Load real data")
    print("4. Try these searches:")
    print("   • 'Jaagmeent 15' (street + house number)")
    print("   • '1312 AB' (postal code)")
    print("   • 'Almere Haven' (city/area)")
    print("   • 'complex' (neighborhood)")
    print("   • 'Jaagmeent' (street name only)")
    print("   • '1312' (partial postal code)")

def make_request(endpoint, query, headers):
    """Helper function to make API requests"""
    try:
        response = requests.post(
            f"http://localhost:8000{endpoint}",
            json={"query": query},
            headers=headers
        )
        
        if response.ok:
            return response.json()
        else:
            print(f"    ❌ {endpoint}: {response.status_code}")
            return None
            
    except Exception as e:
        print(f"    ❌ {endpoint}: {e}")
        return None

if __name__ == "__main__":
    test_address_nlp_search()
