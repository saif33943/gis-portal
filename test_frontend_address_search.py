#!/usr/bin/env python3
"""
Test frontend address search functionality
"""

import requests
import time

def test_frontend_search():
    """Test frontend search functionality"""
    print("🔍 Testing Frontend Address Search...")
    
    # Check if frontend is accessible
    try:
        response = requests.get("http://localhost:3000")
        print(f"   Frontend accessible: {response.status_code}")
    except Exception as e:
        print(f"   Frontend not accessible: {e}")
        return

def test_api_endpoints():
    """Test API endpoints directly"""
    print("\n🔍 Testing API Endpoints...")
    
    # Login
    login_data = {"username": "admin", "password": "admin123"}
    response = requests.post("http://localhost:8000/login", json=login_data)
    
    if response.status_code == 200:
        token = response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
        
        # Test queries
        test_queries = [
            "Oevergriend",
            "1356EC",
            "Almere", 
            "Complex 1120+1272"
        ]
        
        for query in test_queries:
            print(f"   Testing: '{query}'")
            
            # Test address search
            response = requests.post("http://localhost:8000/address-search", 
                                   json={"query": query}, headers=headers)
            if response.status_code == 200:
                results = response.json().get('features', [])
                print(f"     Address search: {len(results)} results")
            else:
                print(f"     Address search: {response.status_code}")
            
            # Test street search
            response = requests.post("http://localhost:8000/street-search", 
                                   json={"query": query}, headers=headers)
            if response.status_code == 200:
                results = response.json().get('features', [])
                print(f"     Street search: {len(results)} results")
            else:
                print(f"     Street search: {response.status_code}")
            
            # Test postal search
            response = requests.post("http://localhost:8000/postal-search", 
                                   json={"query": query}, headers=headers)
            if response.status_code == 200:
                results = response.json().get('features', [])
                print(f"     Postal search: {len(results)} results")
            else:
                print(f"     Postal search: {response.status_code}")
            
            # Test neighborhood search
            response = requests.post("http://localhost:8000/neighborhood-search", 
                                   json={"query": query}, headers=headers)
            if response.status_code == 200:
                results = response.json().get('features', [])
                print(f"     Neighborhood search: {len(results)} results")
            else:
                print(f"     Neighborhood search: {response.status_code}")
            
            print()

if __name__ == "__main__":
    test_frontend_search()
    test_api_endpoints()
    print("\n✅ Frontend address search tests completed!")
    print("\n🎯 To test manually:")
    print("   1. Open http://localhost:3000 in your browser")
    print("   2. Login with admin/admin123")
    print("   3. Try these search queries:")
    print("      - Oevergriend")
    print("      - 1356EC")
    print("      - Almere")
    print("      - Complex 1120+1272")
    print("      - Bouwblok 1120")
