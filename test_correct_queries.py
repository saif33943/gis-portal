#!/usr/bin/env python3
"""
Test with correct queries based on actual data
"""

import requests
import json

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
        print(f"❌ Login failed: {response.status_code}")
        return None

def make_request(endpoint, data, token):
    """Make authenticated request"""
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    
    response = requests.post(f"{BASE_URL}{endpoint}", json=data, headers=headers)
    return response

def test_correct_queries():
    """Test with queries that should work based on actual data"""
    print("🔍 Testing with Correct Queries...")
    
    token = login()
    if not token:
        return
    
    print(f"✅ Logged in successfully")
    
    # Test queries based on actual data
    test_queries = [
        "1356EC",  # Actual postal code in data
        "1356 AB",  # Same postal code with space
        "Almere",   # Actual city in data
        "Oevergriend",  # Actual street name in data
        "Oevergriend 49",  # Actual address in data
        "Complex 1120+1272",  # Actual complex in data
        "Bouwblok 1120"  # Actual bouwblok in data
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

if __name__ == "__main__":
    test_correct_queries()
    print("\n✅ Correct query tests completed!")
