#!/usr/bin/env python3
"""
Debug script for address-based NLP search functionality
"""

import requests
import json
import time

BASE_URL = "http://localhost:8000"

def login():
    """Login and get token"""
    login_data = {
        "username": "admin",
        "password": "admin123"
    }
    
    response = requests.post(f"{BASE_URL}/login", json=login_data)
    if response.status_code == 200:
        token = response.json()["access_token"]
        return token
    else:
        print(f"❌ Login failed: {response.status_code} - {response.text}")
        return None

def make_request(endpoint, data, token):
    """Make authenticated request"""
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    
    response = requests.post(f"{BASE_URL}{endpoint}", json=data, headers=headers)
    return response

def test_address_search():
    """Test address search functionality"""
    print("🔍 Testing Address-Based NLP Search...")
    
    # Login
    token = login()
    if not token:
        return
    
    print(f"✅ Logged in successfully")
    
    # Test queries
    test_queries = [
        "Jaagmeent 15",
        "Jaagmeent",
        "1312 AB",
        "Almere Haven",
        "Complex 1132",
        "Bouwblok A",
        "Amsterdamseweg 123",
        "1234 AB Amsterdam"
    ]
    
    for query in test_queries:
        print(f"\n📝 Testing query: '{query}'")
        
        # Test address search
        response = make_request("/address-search", {"query": query}, token)
        print(f"   Address search: {response.status_code} - {len(response.json().get('features', []))} results")
        
        # Test street search
        response = make_request("/street-search", {"query": query}, token)
        print(f"   Street search: {response.status_code} - {len(response.json().get('features', []))} results")
        
        # Test postal search
        response = make_request("/postal-search", {"query": query}, token)
        print(f"   Postal search: {response.status_code} - {len(response.json().get('features', []))} results")
        
        # Test neighborhood search
        response = make_request("/neighborhood-search", {"query": query}, token)
        print(f"   Neighborhood search: {response.status_code} - {len(response.json().get('features', []))} results")

def test_search_suggestions():
    """Test search suggestions"""
    print("\n🔍 Testing Search Suggestions...")
    
    token = login()
    if not token:
        return
    
    headers = {"Authorization": f"Bearer {token}"}
    
    suggestions = ["Jaag", "1312", "Almere", "Complex"]
    
    for suggestion in suggestions:
        response = requests.get(f"{BASE_URL}/search-suggestions/{suggestion}", headers=headers)
        print(f"   Suggestions for '{suggestion}': {response.status_code} - {response.json()}")

def test_data_structure():
    """Test the structure of loaded data"""
    print("\n🔍 Testing Data Structure...")
    
    token = login()
    if not token:
        return
    
    headers = {"Authorization": f"Bearer {token}"}
    
    # Get VHE data to check structure
    response = requests.get(f"{BASE_URL}/real-vhe-data", headers=headers)
    if response.status_code == 200:
        data = response.json()
        features = data.get('features', [])
        
        if features:
            print(f"   Total VHE features: {len(features)}")
            
            # Check first few features for address properties
            for i, feature in enumerate(features[:3]):
                props = feature.get('properties', {})
                print(f"   Feature {i+1} properties:")
                for key, value in props.items():
                    if key in ['address', 'postal_code', 'city', 'complex', 'bouwblok']:
                        print(f"     {key}: {value}")
        else:
            print("   No VHE features found")
    else:
        print(f"   Failed to get VHE data: {response.status_code}")

def test_frontend_search():
    """Test frontend search functionality"""
    print("\n🔍 Testing Frontend Search...")
    
    # Check if frontend is accessible
    try:
        response = requests.get("http://localhost:3000")
        print(f"   Frontend accessible: {response.status_code}")
    except Exception as e:
        print(f"   Frontend not accessible: {e}")

if __name__ == "__main__":
    print("🚀 Starting Address NLP Debug Tests...")
    
    test_data_structure()
    test_address_search()
    test_search_suggestions()
    test_frontend_search()
    
    print("\n✅ Debug tests completed!")
