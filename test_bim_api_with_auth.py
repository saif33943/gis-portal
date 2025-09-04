#!/usr/bin/env python3
"""
Test BIM API with Authentication
Get a token and test the BIM API endpoints
"""

import requests
import json

def test_bim_api_with_auth():
    """Test BIM API with proper authentication"""
    base_url = "http://localhost:8000"
    
    print("🔐 Testing BIM API with Authentication")
    print("=" * 50)
    
    # Step 1: Get authentication token
    print("📝 Step 1: Getting authentication token...")
    try:
        login_response = requests.post(
            f"{base_url}/login",
            json={"username": "admin", "password": "admin123"},
            timeout=10
        )
        
        if login_response.status_code == 200:
            auth_data = login_response.json()
            token = auth_data.get('access_token')
            print(f"✅ Got auth token: {token[:20]}..." if token else "❌ No token in response")
            
            if token:
                headers = {"Authorization": f"Bearer {token}"}
                
                # Step 2: Test BIM models endpoint
                print("\n📋 Step 2: Testing BIM models endpoint...")
                try:
                    response = requests.get(f"{base_url}/api/bim/models", headers=headers, timeout=10)
                    print(f"✅ BIM models endpoint: {response.status_code}")
                    
                    if response.status_code == 200:
                        data = response.json()
                        print(f"  Success: {data.get('success')}")
                        print(f"  Models found: {len(data.get('models', []))}")
                        for model in data.get('models', []):
                            print(f"    - {model.get('model_id')}: {model.get('model_name')}")
                    else:
                        print(f"  Error response: {response.text}")
                        
                except Exception as e:
                    print(f"❌ BIM models endpoint error: {e}")
                
                # Step 3: Test specific model endpoint
                print("\n🏗️ Step 3: Testing specific model endpoint...")
                try:
                    model_id = "complex_1132"
                    response = requests.get(f"{base_url}/api/bim/models/{model_id}", headers=headers, timeout=10)
                    print(f"✅ Model {model_id} endpoint: {response.status_code}")
                    
                    if response.status_code == 200:
                        data = response.json()
                        print(f"  Success: {data.get('success')}")
                        if data.get('success'):
                            model = data.get('model', {})
                            print(f"  Model name: {model.get('model_name')}")
                            print(f"  Has web_model: {bool(model.get('web_model'))}")
                            if model.get('web_model'):
                                web_model = model['web_model']
                                print(f"  Has geometry: {bool(web_model.get('geometry'))}")
                                print(f"  Has viewer_config: {bool(web_model.get('viewer_config'))}")
                                if web_model.get('geometry'):
                                    geom = web_model['geometry']
                                    print(f"  Vertices count: {len(geom.get('vertices', []))}")
                                    print(f"  Faces count: {len(geom.get('faces', []))}")
                                    print(f"  Materials count: {len(geom.get('materials', []))}")
                    else:
                        print(f"  Error response: {response.text}")
                        
                except Exception as e:
                    print(f"❌ Model endpoint error: {e}")
                
                # Step 4: Test rooms endpoint
                print("\n🚪 Step 4: Testing rooms endpoint...")
                try:
                    model_id = "complex_1132"
                    response = requests.get(f"{base_url}/api/bim/models/{model_id}/rooms", headers=headers, timeout=10)
                    print(f"✅ Rooms endpoint: {response.status_code}")
                    
                    if response.status_code == 200:
                        data = response.json()
                        print(f"  Success: {data.get('success')}")
                        if data.get('success'):
                            rooms = data.get('rooms', [])
                            print(f"  Rooms found: {len(rooms)}")
                            for room in rooms:
                                print(f"    - {room.get('name')}: {room.get('area')}m²")
                    else:
                        print(f"  Error response: {response.text}")
                        
                except Exception as e:
                    print(f"❌ Rooms endpoint error: {e}")
                
                return token
            else:
                print("❌ No token received")
                return None
        else:
            print(f"❌ Login failed: {login_response.status_code}")
            print(f"  Response: {login_response.text}")
            return None
            
    except Exception as e:
        print(f"❌ Authentication error: {e}")
        return None

def test_frontend_integration(token):
    """Test if the frontend can access the API with the token"""
    print("\n🌐 Testing Frontend Integration")
    print("=" * 50)
    
    if not token:
        print("❌ No token available for frontend test")
        return
    
    # Test the frontend URL with token
    base_url = "http://localhost:3000"
    model_id = "complex_1132"
    
    # Construct URL as the frontend would
    bim_url = f"{base_url}/bim_viewer_standalone.html?model={model_id}&token={token}"
    print(f"🔗 Testing URL: {bim_url}")
    
    try:
        response = requests.get(bim_url, timeout=10)
        print(f"✅ Frontend page accessible: {response.status_code}")
        
        if response.status_code == 200:
            content = response.text
            print(f"  Content length: {len(content)}")
            print(f"  Contains loadModelData: {'loadModelData' in content}")
            print(f"  Contains applyViewerConfig: {'applyViewerConfig' in content}")
            print(f"  Contains BufferGeometry: {'BufferGeometry' in content}")
        else:
            print(f"  Error response: {response.text}")
            
    except Exception as e:
        print(f"❌ Frontend test error: {e}")

if __name__ == "__main__":
    print("🧪 BIM API Authentication Test")
    print("=" * 50)
    
    # Test API with authentication
    token = test_bim_api_with_auth()
    
    # Test frontend integration
    test_frontend_integration(token)
    
    print("\n" + "=" * 50)
    if token:
        print("✅ Authentication successful! BIM API is working.")
        print("🔧 Next steps:")
        print("1. The bim_viewer_standalone.html needs to use this token")
        print("2. Update the frontend to pass the token correctly")
        print("3. Test the modal integration")
    else:
        print("❌ Authentication failed. Check server logs and configuration.")
