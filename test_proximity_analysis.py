#!/usr/bin/env python3
"""
Test script to verify proximity analysis and direction search functionality
"""

import requests
import json
import time

def test_proximity_analysis():
    print("🧭 Testing Proximity Analysis and Direction Search...")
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
    
    # Test direction search queries
    direction_queries = [
        "north-east private buitenruimte",
        "southwest prive buitenruimte",
        "north private outdoor space",
        "east gebouw",
        "noord-oost prive",
        "zuidwest buitenruimte"
    ]
    
    print("\n🔍 Testing Direction Search Queries:")
    print("-" * 40)
    
    for query in direction_queries:
        print(f"\n📝 Query: '{query}'")
        
        try:
            response = requests.post(
                "http://localhost:8000/direction-search",
                json={"query": query},
                headers=headers
            )
            
            if response.ok:
                data = response.json()
                count = data.get('count', 0)
                features = data.get('features', [])
                
                print(f"  ✅ Found {count} results")
                
                if features:
                    print(f"  📍 Sample results:")
                    for i, feature in enumerate(features[:3]):  # Show first 3
                        props = feature.get('properties', {})
                        direction = props.get('direction', 'Unknown')
                        distance = props.get('distance', 0)
                        pand_id = props.get('pand_id', 'Unknown')
                        nearest_gebouw = props.get('nearest_gebouw', 'Unknown')
                        
                        print(f"    {i+1}. 🧭 {pand_id} → {direction} ({distance}m) → {nearest_gebouw}")
                else:
                    print(f"  ⚠️  No results found")
                    
            else:
                print(f"  ❌ Error: {response.status_code}")
                
        except Exception as e:
            print(f"  ❌ Exception: {e}")
    
    # Test regular search to compare
    print("\n🔍 Testing Regular Search (for comparison):")
    print("-" * 40)
    
    regular_queries = [
        "gebouw in Almere",
        "private buitenruimte",
        "pand gebied"
    ]
    
    for query in regular_queries:
        print(f"\n📝 Query: '{query}'")
        
        try:
            response = requests.post(
                "http://localhost:8000/real-search",
                json={"query": query},
                headers=headers
            )
            
            if response.ok:
                data = response.json()
                count = len(data.get('features', []))
                print(f"  ✅ Found {count} results")
            else:
                print(f"  ❌ Error: {response.status_code}")
                
        except Exception as e:
            print(f"  ❌ Exception: {e}")
    
    # Test API endpoints
    print("\n🔧 Testing API Endpoints:")
    print("-" * 40)
    
    endpoints = [
        ("/real-pand-data", "PAND Data"),
        ("/real-vhe-data", "VHE Data"),
        ("/real-data-stats", "Data Statistics")
    ]
    
    for endpoint, name in endpoints:
        try:
            response = requests.get(f"http://localhost:8000{endpoint}", headers=headers)
            if response.ok:
                data = response.json()
                if 'features' in data:
                    count = len(data['features'])
                    print(f"  ✅ {name}: {count} features")
                elif 'total_pand_features' in data:
                    print(f"  ✅ {name}: {data['total_pand_features']} PAND, {data['total_vhe_features']} VHE")
                else:
                    print(f"  ✅ {name}: OK")
            else:
                print(f"  ❌ {name}: {response.status_code}")
        except Exception as e:
            print(f"  ❌ {name}: {e}")
    
    print("\n🎯 Direction Search Examples:")
    print("-" * 40)
    print("Try these queries in the search bar:")
    print("  • 'north-east private buitenruimte'")
    print("  • 'southwest prive buitenruimte'")
    print("  • 'noord-oost prive'")
    print("  • 'zuidwest buitenruimte'")
    print("  • 'north gebouw'")
    print("  • 'east private outdoor space'")
    
    print("\n✨ Proximity Analysis Features:")
    print("-" * 40)
    print("  • Calculates orientation of private outdoor spaces relative to buildings")
    print("  • Supports cardinal directions (North, South, East, West)")
    print("  • Supports intercardinal directions (Northeast, Southwest, etc.)")
    print("  • Shows distance between shapes")
    print("  • Identifies nearest building for each private space")
    print("  • Supports both English and Dutch direction keywords")

if __name__ == "__main__":
    test_proximity_analysis()
