#!/usr/bin/env python3
"""
Test BIM Integration API Endpoints
"""

import requests
import json

def test_bim_api():
    """Test BIM API endpoints"""
    
    base_url = "http://localhost:8000"
    
    print("🧪 Testing BIM Integration API")
    print("=" * 50)
    
    # Login to get token
    print("🔐 Logging in...")
    login_response = requests.post(f"{base_url}/login", 
                                 json={"username": "admin", "password": "admin123"})
    
    if login_response.status_code != 200:
        print("❌ Failed to login")
        return
    
    token = login_response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    print("✅ Login successful")
    
    # Test BIM health check
    print("\n🏥 Testing BIM health check...")
    health_response = requests.get(f"{base_url}/bim/health", headers=headers)
    
    if health_response.status_code == 200:
        health_data = health_response.json()
        print(f"✅ BIM Health: {health_data['status']}")
        print(f"   Database connected: {health_data['database_connected']}")
        print(f"   Models count: {health_data['models_count']}")
        print(f"   Rooms count: {health_data['rooms_count']}")
    else:
        print(f"❌ Health check failed: {health_response.status_code}")
    
    # Test get BIM models
    print("\n🏗️ Testing get BIM models...")
    models_response = requests.get(f"{base_url}/bim/models", headers=headers)
    
    if models_response.status_code == 200:
        models = models_response.json()
        print(f"✅ Found {len(models)} BIM models")
        for model in models:
            print(f"   - {model['model_name']} ({model['model_id']})")
    else:
        print(f"❌ Get models failed: {models_response.status_code}")
    
    # Test get VHE with BIM data
    print("\n🔗 Testing get VHE with BIM data...")
    vhe_response = requests.get(f"{base_url}/bim/vhe/test_vhe_001/bim", headers=headers)
    
    if vhe_response.status_code == 200:
        vhe_data = vhe_response.json()
        print(f"✅ VHE BIM data found:")
        print(f"   VHE ID: {vhe_data['vhe_id']}")
        print(f"   Room: {vhe_data['room_name']}")
        print(f"   Type: {vhe_data['room_type']}")
        print(f"   Area: {vhe_data['area_sqm']} m²")
    elif vhe_response.status_code == 404:
        print("ℹ️ VHE BIM data not found (expected for test data)")
    else:
        print(f"❌ Get VHE BIM data failed: {vhe_response.status_code}")
    
    # Test room search
    print("\n🔍 Testing room search...")
    search_data = {
        "room_type": "Office",
        "floor_level": 1
    }
    search_response = requests.post(f"{base_url}/bim/search/rooms", 
                                  json=search_data, headers=headers)
    
    if search_response.status_code == 200:
        search_results = search_response.json()
        print(f"✅ Room search completed:")
        print(f"   Total results: {search_results['total_results']}")
        for room in search_results['rooms'][:3]:  # Show first 3
            print(f"   - {room.get('room_name', 'Unknown')} ({room['vhe_id']})")
    else:
        print(f"❌ Room search failed: {search_response.status_code}")
    
    # Test BIM statistics
    print("\n📊 Testing BIM statistics...")
    stats_response = requests.get(f"{base_url}/bim/statistics", headers=headers)
    
    if stats_response.status_code == 200:
        stats = stats_response.json()
        print(f"✅ BIM Statistics:")
        print(f"   Total models: {stats['total_models']}")
        print(f"   Total rooms: {stats['total_rooms']}")
        print(f"   Total documents: {stats['total_documents']}")
        print(f"   Room types: {stats['room_types']}")
    else:
        print(f"❌ Statistics failed: {stats_response.status_code}")
    
    print("\n✅ BIM API testing completed!")

if __name__ == "__main__":
    test_bim_api()
