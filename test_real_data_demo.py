#!/usr/bin/env python3
"""
Demo script to test real data integration
"""

import requests
import json

def test_real_data():
    print("🧪 Testing Real Data Integration")
    print("=" * 50)
    
    # Base URL
    base_url = "http://localhost:8000"
    
    # Login to get token
    print("🔐 Logging in...")
    login_response = requests.post(f"{base_url}/login", json={
        "username": "admin",
        "password": "admin123"
    })
    
    if login_response.status_code != 200:
        print("❌ Login failed")
        return
    
    token = login_response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    
    print("✅ Login successful")
    
    # Test real data endpoints
    print("\n📊 Testing Real Data Endpoints:")
    
    # Test PAND data
    print("🏗️  Testing PAND data...")
    pand_response = requests.get(f"{base_url}/real-pand-data", headers=headers)
    if pand_response.status_code == 200:
        pand_data = pand_response.json()
        pand_count = len(pand_data.get("features", []))
        print(f"   ✅ PAND data: {pand_count} features loaded")
        
        # Show sample PAND features
        if pand_count > 0:
            sample_pand = pand_data["features"][0]
            print(f"   📍 Sample PAND: {sample_pand['properties'].get('pand_id', 'N/A')} - {sample_pand['properties'].get('pand_type', 'N/A')}")
    else:
        print(f"   ❌ PAND data failed: {pand_response.status_code}")
    
    # Test VHE data
    print("🏠 Testing VHE data...")
    vhe_response = requests.get(f"{base_url}/real-vhe-data", headers=headers)
    if vhe_response.status_code == 200:
        vhe_data = vhe_response.json()
        vhe_count = len(vhe_data.get("features", []))
        print(f"   ✅ VHE data: {vhe_count} features loaded")
        
        # Show sample VHE features
        if vhe_count > 0:
            sample_vhe = vhe_data["features"][0]
            print(f"   📍 Sample VHE: {sample_vhe['properties'].get('vhe_id', 'N/A')} - {sample_vhe['properties'].get('address', 'N/A')}")
    else:
        print(f"   ❌ VHE data failed: {vhe_response.status_code}")
    
    # Test real search
    print("\n🔍 Testing Real Search:")
    search_queries = [
        "gebouw",
        "jaagmeent", 
        "pand gebied",
        "residential"
    ]
    
    for query in search_queries:
        print(f"   Searching for: '{query}'...")
        search_response = requests.post(f"{base_url}/real-search", 
                                      json={"query": query}, 
                                      headers=headers)
        
        if search_response.status_code == 200:
            search_data = search_response.json()
            result_count = len(search_data.get("features", []))
            print(f"   ✅ Found {result_count} results")
            
            # Show parsed query info
            parsed = search_data.get("parsed", {})
            if parsed:
                print(f"      📝 Parsed: category={parsed.get('category', 'N/A')}, location={parsed.get('location', 'N/A')}")
        else:
            print(f"   ❌ Search failed: {search_response.status_code}")
    
    print("\n🎉 Real Data Integration Test Complete!")
    print("\n🌐 Open your browser and go to: http://localhost:3000")
    print("   Login with: admin / admin123")
    print("   Try clicking 'Load Real PAND Data' or 'Load Real VHE Data'")
    print("   Or search for: 'gebouw', 'jaagmeent', 'pand gebied'")

if __name__ == "__main__":
    test_real_data()
