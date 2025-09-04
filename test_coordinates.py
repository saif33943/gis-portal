#!/usr/bin/env python3
"""
Test script to check coordinates returned by direction search
"""

import requests
import json
import time

def test_coordinates():
    print("🧭 Testing Direction Search Coordinates...")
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
    
    # Test direction search and check coordinates
    test_query = "north-east private buitenruimte"
    print(f"\n🔍 Testing query: '{test_query}'")
    
    try:
        response = requests.post(
            "http://localhost:8000/direction-search",
            json={"query": test_query},
            headers=headers
        )
        
        if response.ok:
            data = response.json()
            count = data.get('count', 0)
            features = data.get('features', [])
            
            print(f"✅ Found {count} results")
            
            if features:
                print(f"\n📍 Coordinate Analysis (first 5 results):")
                print("-" * 50)
                
                for i, feature in enumerate(features[:5]):
                    geometry = feature.get('geometry', {})
                    coordinates = geometry.get('coordinates', [])
                    properties = feature.get('properties', {})
                    
                    print(f"\nResult {i+1}:")
                    print(f"  🆔 Pand ID: {properties.get('pand_id', 'Unknown')}")
                    print(f"  📍 Coordinates: {coordinates}")
                    print(f"  🧭 Direction: {properties.get('direction', 'Unknown')}")
                    print(f"  📏 Distance: {properties.get('distance', 0)}m")
                    print(f"  🏗️  Nearest Gebouw: {properties.get('nearest_gebouw', 'Unknown')}")
                    
                    # Check if coordinates look reasonable
                    if len(coordinates) == 2:
                        lon, lat = coordinates
                        print(f"  🌍 Longitude: {lon}")
                        print(f"  🌍 Latitude: {lat}")
                        
                        # Check if coordinates are in reasonable range for Netherlands
                        if 3.0 <= lon <= 8.0 and 50.0 <= lat <= 54.0:
                            print(f"  ✅ Coordinates look reasonable for Netherlands")
                        else:
                            print(f"  ⚠️  Coordinates may be in wrong coordinate system")
                    else:
                        print(f"  ❌ Invalid coordinate format")
                        
            else:
                print(f"  ⚠️  No results found")
                
        else:
            print(f"  ❌ Error: {response.status_code}")
            
    except Exception as e:
        print(f"  ❌ Exception: {e}")
    
    # Also test regular PAND data to compare coordinates
    print(f"\n🔍 Testing regular PAND data for comparison:")
    print("-" * 50)
    
    try:
        response = requests.get("http://localhost:8000/real-pand-data", headers=headers)
        
        if response.ok:
            data = response.json()
            features = data.get('features', [])
            
            if features:
                # Get first few PAND features to check their coordinates
                print(f"✅ Found {len(features)} PAND features")
                
                for i, feature in enumerate(features[:3]):
                    geometry = feature.get('geometry', {})
                    coordinates = geometry.get('coordinates', [])
                    properties = feature.get('properties', {})
                    
                    print(f"\nPAND {i+1}:")
                    print(f"  🆔 Pand ID: {properties.get('pand_id', 'Unknown')}")
                    print(f"  🏷️  Type: {properties.get('pand_type', 'Unknown')}")
                    
                    if geometry.get('type') == 'Polygon':
                        # For polygons, show first coordinate
                        if coordinates and coordinates[0]:
                            first_coord = coordinates[0][0]
                            print(f"  📍 First coordinate: {first_coord}")
                    elif geometry.get('type') == 'MultiPolygon':
                        # For multipolygons, show first coordinate of first polygon
                        if coordinates and coordinates[0] and coordinates[0][0]:
                            first_coord = coordinates[0][0][0]
                            print(f"  📍 First coordinate: {first_coord}")
                    else:
                        print(f"  📍 Geometry type: {geometry.get('type', 'Unknown')}")
                        
            else:
                print(f"  ⚠️  No PAND features found")
                
        else:
            print(f"  ❌ Error: {response.status_code}")
            
    except Exception as e:
        print(f"  ❌ Exception: {e}")

if __name__ == "__main__":
    test_coordinates()
