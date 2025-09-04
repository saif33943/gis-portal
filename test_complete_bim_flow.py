#!/usr/bin/env python3
"""
Complete BIM Flow Test
Tests the entire user navigation flow to BIM model
"""

import requests
import json
import time
import webbrowser

def test_complete_bim_flow():
    """Test the complete BIM navigation flow"""
    
    base_url = "http://localhost:8000"
    web_url = "http://localhost:3000"
    
    print("🧪 Testing Complete BIM Navigation Flow")
    print("=" * 60)
    
    # Step 1: Test Server Health
    print("1️⃣ Testing Server Health...")
    try:
        health_response = requests.get(f"{base_url}/health", timeout=5)
        if health_response.status_code == 200:
            print("   ✅ Main server is healthy")
        else:
            print(f"   ❌ Main server health check failed: {health_response.status_code}")
            return
    except Exception as e:
        print(f"   ❌ Cannot connect to server: {e}")
        return
    
    # Step 2: Test Authentication
    print("\n2️⃣ Testing Authentication...")
    try:
        login_response = requests.post(f"{base_url}/login", 
                                     json={"username": "admin", "password": "admin123"})
        
        if login_response.status_code == 200:
            token = login_response.json()["access_token"]
            headers = {"Authorization": f"Bearer {token}"}
            print("   ✅ Authentication successful")
        else:
            print(f"   ❌ Authentication failed: {login_response.status_code}")
            return
    except Exception as e:
        print(f"   ❌ Authentication error: {e}")
        return
    
    # Step 3: Test BIM API Endpoints
    print("\n3️⃣ Testing BIM API Endpoints...")
    
    # Test BIM health
    try:
        bim_health = requests.get(f"{base_url}/bim/health", headers=headers)
        if bim_health.status_code == 200:
            health_data = bim_health.json()
            print(f"   ✅ BIM Health: {health_data['status']}")
            print(f"      Models: {health_data['models_count']}, Rooms: {health_data['rooms_count']}")
        else:
            print(f"   ❌ BIM health check failed: {bim_health.status_code}")
    except Exception as e:
        print(f"   ❌ BIM health check error: {e}")
    
    # Test BIM models
    try:
        models_response = requests.get(f"{base_url}/bim/models", headers=headers)
        if models_response.status_code == 200:
            models = models_response.json()
            print(f"   ✅ BIM Models: {len(models)} available")
            for model in models:
                print(f"      - {model['model_name']} ({model['model_id']})")
        else:
            print(f"   ❌ BIM models failed: {models_response.status_code}")
    except Exception as e:
        print(f"   ❌ BIM models error: {e}")
    
    # Test VHE-BIM data
    try:
        vhe_response = requests.get(f"{base_url}/bim/vhe/test_vhe_001/bim", headers=headers)
        if vhe_response.status_code == 200:
            vhe_data = vhe_response.json()
            print(f"   ✅ VHE BIM Data: {vhe_data['room_name']} ({vhe_data['vhe_id']})")
        elif vhe_response.status_code == 404:
            print("   ℹ️ VHE BIM data not found (expected for test)")
        else:
            print(f"   ❌ VHE BIM data failed: {vhe_response.status_code}")
    except Exception as e:
        print(f"   ❌ VHE BIM data error: {e}")
    
    # Step 4: Test Web Interface
    print("\n4️⃣ Testing Web Interface...")
    try:
        web_response = requests.get(web_url, timeout=5)
        if web_response.status_code == 200:
            print("   ✅ Web interface is accessible")
        else:
            print(f"   ❌ Web interface failed: {web_response.status_code}")
    except Exception as e:
        print(f"   ❌ Web interface error: {e}")
    
    # Step 5: Test 3D Viewer
    print("\n5️⃣ Testing 3D Viewer...")
    try:
        viewer_response = requests.get(f"{web_url}/3d_viewer.html", timeout=5)
        if viewer_response.status_code == 200:
            print("   ✅ 3D BIM Viewer is accessible")
        else:
            print(f"   ❌ 3D BIM Viewer failed: {viewer_response.status_code}")
    except Exception as e:
        print(f"   ❌ 3D BIM Viewer error: {e}")
    
    # Step 6: User Navigation Flow Summary
    print("\n6️⃣ User Navigation Flow Summary")
    print("   📋 Complete Flow:")
    print("      1. User visits: http://localhost:3000")
    print("      2. User logs in: admin / admin123")
    print("      3. User clicks: 🏗️ Open 3D BIM Viewer")
    print("      4. 3D viewer opens in new tab")
    print("      5. User selects building model")
    print("      6. User navigates 3D space")
    print("      7. User clicks rooms to see VHE data")
    
    # Step 7: Open the interfaces for manual testing
    print("\n7️⃣ Opening Interfaces for Manual Testing...")
    print("   🌐 Opening main portal...")
    webbrowser.open(web_url)
    
    time.sleep(2)
    
    print("   🏗️ Opening 3D BIM viewer...")
    webbrowser.open(f"{web_url}/3d_viewer.html")
    
    print("\n✅ Complete BIM Flow Test Finished!")
    print("\n🎯 Manual Testing Instructions:")
    print("   1. In the main portal, login with admin/admin123")
    print("   2. Click the '🏗️ Open 3D BIM Viewer' button")
    print("   3. In the 3D viewer, select a building model")
    print("   4. Navigate using mouse: orbit, scroll to zoom")
    print("   5. Click on colored rooms to see VHE data")
    print("   6. Use the search box to find specific VHE IDs")

if __name__ == "__main__":
    test_complete_bim_flow()
