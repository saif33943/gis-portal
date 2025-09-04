#!/usr/bin/env python3
"""
Test script to verify polygon styling changes
"""

import requests
import json

def test_polygon_styling():
    print("🎨 Testing Polygon Styling Changes...")
    
    # Login first
    login_data = {"username": "admin", "password": "admin123"}
    login_response = requests.post("http://localhost:8000/login", json=login_data)
    
    if not login_response.ok:
        print("❌ Login failed")
        return
    
    token = login_response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    
    # Get real PAND data
    pand_response = requests.get("http://localhost:8000/real-pand-data", headers=headers)
    
    if not pand_response.ok:
        print("❌ Failed to get PAND data")
        return
    
    pand_data = pand_response.json()
    features = pand_data.get("features", [])
    
    print(f"📊 Found {len(features)} PAND features")
    
    # Analyze pand types
    pand_types = {}
    for feature in features:
        pand_type = feature.get("properties", {}).get("pand_type", "Unknown")
        pand_types[pand_type] = pand_types.get(pand_type, 0) + 1
    
    print("\n🏗️ PAND Types Found:")
    for pand_type, count in pand_types.items():
        print(f"  • {pand_type}: {count} features")
    
    # Check for specific types we're styling
    has_prive = any("prive buitenruimte" in pt.lower() for pt in pand_types.keys())
    has_gebouw = any("gebouw" in pt.lower() for pt in pand_types.keys())
    
    print(f"\n🎨 Styling Check:")
    print(f"  • Prive buitenruimte found: {'✅' if has_prive else '❌'}")
    print(f"  • Gebouw found: {'✅' if has_gebouw else '❌'}")
    
    if has_prive and has_gebouw:
        print("\n✨ Expected Colors:")
        print("  • Prive buitenruimte: Green (#4ade80) with 40% opacity")
        print("  • Gebouw: Gray (#6b7280) with 50% opacity")
        print("  • Boundaries: Transparent (invisible)")
        print("\n🎯 To see the changes:")
        print("  1. Open http://localhost:3000")
        print("  2. Login with admin/admin123")
        print("  3. Click '🗺️ Load All Real Data'")
        print("  4. Zoom in to level 14+")
        print("  5. Look for green areas (private spaces) and gray areas (buildings)")
        print("  6. Notice no visible boundaries")
    else:
        print("\n⚠️  Some expected PAND types not found in data")

if __name__ == "__main__":
    test_polygon_styling()
