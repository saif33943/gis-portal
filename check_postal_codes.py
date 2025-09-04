#!/usr/bin/env python3
"""
Check postal codes in the data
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

def check_postal_codes():
    """Check postal codes in the data"""
    print("🔍 Checking Postal Codes in Data...")
    
    token = login()
    if not token:
        return
    
    headers = {"Authorization": f"Bearer {token}"}
    
    # Get VHE data
    response = requests.get(f"{BASE_URL}/real-vhe-data", headers=headers)
    if response.status_code == 200:
        data = response.json()
        features = data.get('features', [])
        
        postal_codes = set()
        cities = set()
        
        for feature in features:
            props = feature.get('properties', {})
            if props.get('postal_code'):
                postal_codes.add(props.get('postal_code'))
            if props.get('city'):
                cities.add(props.get('city'))
        
        print(f"   Total features: {len(features)}")
        print(f"   Unique postal codes: {len(postal_codes)}")
        print(f"   Unique cities: {len(cities)}")
        
        print("\n   Sample postal codes:")
        for code in sorted(list(postal_codes))[:20]:
            print(f"     {code}")
        
        print("\n   Sample cities:")
        for city in sorted(list(cities))[:10]:
            print(f"     {city}")
        
        # Check if "1312AB" exists
        if "1312AB" in postal_codes:
            print(f"\n   ✅ '1312AB' found in data")
        else:
            print(f"\n   ❌ '1312AB' NOT found in data")
        
        # Check if "Almere Haven" exists
        if "Almere Haven" in cities:
            print(f"   ✅ 'Almere Haven' found in cities")
        else:
            print(f"   ❌ 'Almere Haven' NOT found in cities")
            # Check for partial matches
            almere_cities = [city for city in cities if "almere" in city.lower()]
            print(f"   Almere-related cities: {almere_cities}")

if __name__ == "__main__":
    check_postal_codes()
    print("\n✅ Postal code check completed!")
