#!/usr/bin/env python3
"""
Test script for Dutch spatial search functionality
"""

import requests
import json

BASE_URL = "http://localhost:8000"

def test_login():
    """Test login to get authentication token"""
    login_data = {
        "username": "admin",
        "password": "admin123"
    }
    
    response = requests.post(f"{BASE_URL}/login", json=login_data)
    if response.status_code == 200:
        token = response.json()["access_token"]
        return f"Bearer {token}"
    else:
        print(f"Login failed: {response.status_code}")
        return None

def test_dutch_search_queries(token):
    """Test various Dutch spatial search queries"""
    headers = {"Authorization": token}
    
    print("\n=== Testing Dutch Spatial Search Queries ===")
    
    # Test queries that should work with the new Dutch categories
    test_queries = [
        "pand gebied near Almere",
        "vbo objects in Almere",
        "flood risk areas",
        "energy efficient buildings",
        "high risk flood zones",
        "postal code 1315 HR",
        "evacuation zones"
    ]
    
    for query in test_queries:
        print(f"\n🔍 Testing: '{query}'")
        
        search_data = {"query": query}
        response = requests.post(f"{BASE_URL}/search", json=search_data, headers=headers)
        
        if response.status_code == 200:
            data = response.json()
            parsed = data.get('parsed', {})
            features = data.get('features', [])
            
            print(f"   ✅ Query parsed successfully")
            print(f"   📍 Category: {parsed.get('category', 'None')}")
            print(f"   📍 Location: {parsed.get('location', 'None')}")
            print(f"   📍 Filter Type: {parsed.get('filter_type', 'None')}")
            print(f"   📍 Results: {len(features)} features found")
            
            if features:
                first_feature = features[0]['properties']
                print(f"   📍 Sample: {first_feature.get('name', 'N/A')}")
        else:
            print(f"   ❌ Search failed: {response.status_code}")

def test_semantic_search_enhancements(token):
    """Test semantic search enhancements"""
    headers = {"Authorization": token}
    
    print("\n=== Testing Semantic Search Enhancements ===")
    
    # Test queries that should trigger specific Dutch spatial data categories
    semantic_queries = [
        "water management areas",
        "residential buildings with energy labels",
        "flood protection measures",
        "sustainable buildings in Almere",
        "waterfront properties"
    ]
    
    for query in semantic_queries:
        print(f"\n🧠 Testing semantic: '{query}'")
        
        search_data = {"query": query}
        response = requests.post(f"{BASE_URL}/search", json=search_data, headers=headers)
        
        if response.status_code == 200:
            data = response.json()
            parsed = data.get('parsed', {})
            
            print(f"   ✅ Semantic parsing successful")
            print(f"   🎯 Detected category: {parsed.get('category', 'None')}")
            print(f"   🎯 Spatial filter: {parsed.get('spatial_filter', 'None')}")
            print(f"   🎯 Filter type: {parsed.get('filter_type', 'None')}")
        else:
            print(f"   ❌ Semantic search failed: {response.status_code}")

def main():
    print("🇳🇱 Testing Dutch Spatial Search Functionality")
    print("=" * 60)
    
    # Get authentication token
    token = test_login()
    if not token:
        print("❌ Cannot proceed without authentication")
        return
    
    # Test Dutch search queries
    test_dutch_search_queries(token)
    
    # Test semantic search enhancements
    test_semantic_search_enhancements(token)
    
    print("\n" + "=" * 60)
    print("✅ Dutch spatial search testing completed!")
    print("\n📋 Summary of new features:")
    print("   • PAND (Flood Areas) data: 7 areas with risk levels")
    print("   • VBO (Residential Objects) data: 15 buildings with energy labels")
    print("   • Enhanced NLP parser with Dutch spatial categories")
    print("   • Flood risk analysis and building statistics")
    print("   • Role-based access control for sensitive data")

if __name__ == "__main__":
    main()
