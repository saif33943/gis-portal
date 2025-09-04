#!/usr/bin/env python3
"""
Test script for PAND and VBO endpoints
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

def test_pand_gebieden(token):
    """Test PAND (flood areas) endpoint"""
    headers = {"Authorization": token}
    
    print("\n=== Testing PAND (Flood Areas) Endpoint ===")
    
    # Test without filters
    response = requests.get(f"{BASE_URL}/pand-gebieden", headers=headers)
    if response.status_code == 200:
        data = response.json()
        print(f"✅ PAND endpoint working - Found {len(data['features'])} flood areas")
        
        # Show first result
        if data['features']:
            first_pand = data['features'][0]['properties']
            print(f"   Sample: {first_pand['pand_id']} - {first_pand['pand_type']} (Risk: {first_pand['flood_risk_level']})")
    else:
        print(f"❌ PAND endpoint failed: {response.status_code}")
    
    # Test with filter
    response = requests.get(f"{BASE_URL}/pand-gebieden?flood_risk_level=high", headers=headers)
    if response.status_code == 200:
        data = response.json()
        print(f"✅ PAND filter working - Found {len(data['features'])} high-risk areas")
    else:
        print(f"❌ PAND filter failed: {response.status_code}")

def test_vbo_objects(token):
    """Test VBO (residential objects) endpoint"""
    headers = {"Authorization": token}
    
    print("\n=== Testing VBO (Residential Objects) Endpoint ===")
    
    # Test without filters
    response = requests.get(f"{BASE_URL}/vbo-objects", headers=headers)
    if response.status_code == 200:
        data = response.json()
        print(f"✅ VBO endpoint working - Found {len(data['features'])} residential objects")
        
        # Show first result
        if data['features']:
            first_vbo = data['features'][0]['properties']
            print(f"   Sample: {first_vbo['vbo_id']} - {first_vbo['address']} (Energy: {first_vbo['energy_label']})")
    else:
        print(f"❌ VBO endpoint failed: {response.status_code}")
    
    # Test with filter
    response = requests.get(f"{BASE_URL}/vbo-objects?energy_label=A++", headers=headers)
    if response.status_code == 200:
        data = response.json()
        print(f"✅ VBO filter working - Found {len(data['features'])} A++ energy label buildings")
    else:
        print(f"❌ VBO filter failed: {response.status_code}")

def test_flood_risk_analysis(token):
    """Test flood risk analysis endpoint (requires analyst role)"""
    headers = {"Authorization": token}
    
    print("\n=== Testing Flood Risk Analysis Endpoint ===")
    
    response = requests.get(f"{BASE_URL}/flood-risk-analysis", headers=headers)
    if response.status_code == 200:
        data = response.json()
        print(f"✅ Flood risk analysis working - Found {len(data['flood_risk_analysis'])} risk assessments")
        
        # Show first result
        if data['flood_risk_analysis']:
            first_risk = data['flood_risk_analysis'][0]
            print(f"   Sample: {first_risk['pand_id']} - {first_risk['flood_risk_level']} risk with {first_risk['num_buildings']} buildings")
    else:
        print(f"❌ Flood risk analysis failed: {response.status_code}")

def test_building_statistics(token):
    """Test building statistics endpoint"""
    headers = {"Authorization": token}
    
    print("\n=== Testing Building Statistics Endpoint ===")
    
    response = requests.get(f"{BASE_URL}/building-statistics", headers=headers)
    if response.status_code == 200:
        data = response.json()
        print(f"✅ Building statistics working - Found {len(data['building_statistics'])} postal code areas")
        
        # Show first result
        if data['building_statistics']:
            first_stat = data['building_statistics'][0]
            print(f"   Sample: {first_stat['postal_code']} - {first_stat['total_buildings']} buildings")
    else:
        print(f"❌ Building statistics failed: {response.status_code}")

def main():
    print("🚀 Testing PAND and VBO Endpoints")
    print("=" * 50)
    
    # Get authentication token
    token = test_login()
    if not token:
        print("❌ Cannot proceed without authentication")
        return
    
    # Test all endpoints
    test_pand_gebieden(token)
    test_vbo_objects(token)
    test_flood_risk_analysis(token)
    test_building_statistics(token)
    
    print("\n" + "=" * 50)
    print("✅ PAND and VBO testing completed!")

if __name__ == "__main__":
    main()
