#!/usr/bin/env python3
"""
Test BIM Modal Debug
Debug the BIM modal integration to see what's happening
"""

import requests
import json

def test_bim_modal_integration():
    """Test the complete BIM modal integration flow"""
    base_url = "http://localhost:3000"
    
    print("🔍 Testing BIM Modal Integration")
    print("=" * 50)
    
    # Step 1: Test the main page
    print("📄 Step 1: Testing main page...")
    try:
        response = requests.get(f"{base_url}/", timeout=10)
        print(f"✅ Main page accessible: {response.status_code}")
        
        if response.status_code == 200:
            content = response.text
            print(f"  Content length: {len(content)}")
            print(f"  Contains openBIMModal: {'openBIMModal' in content}")
            print(f"  Contains openBIMForSelected: {'openBIMForSelected' in content}")
            print(f"  Contains bimModal: {'bimModal' in content}")
        else:
            print(f"  Error response: {response.text}")
            
    except Exception as e:
        print(f"❌ Main page error: {e}")
    
    # Step 2: Test the standalone BIM viewer page
    print("\n🏗️ Step 2: Testing standalone BIM viewer...")
    try:
        response = requests.get(f"{base_url}/bim_viewer_standalone.html", timeout=10)
        print(f"✅ Standalone viewer accessible: {response.status_code}")
        
        if response.status_code == 200:
            content = response.text
            print(f"  Content length: {len(content)}")
            print(f"  Contains loadModelData: {'loadModelData' in content}")
            print(f"  Contains applyViewerConfig: {'applyViewerConfig' in content}")
            print(f"  Contains BufferGeometry: {'BufferGeometry' in content}")
        else:
            print(f"  Error response: {response.text}")
            
    except Exception as e:
        print(f"❌ Standalone viewer error: {e}")
    
    # Step 3: Test the BIM viewer with a specific model ID
    print("\n🔗 Step 3: Testing BIM viewer with model ID...")
    try:
        # Test with the expected model ID
        model_id = "complex_1132"
        test_url = f"{base_url}/bim_viewer_standalone.html?model={model_id}&token=test_token"
        print(f"  Testing URL: {test_url}")
        
        response = requests.get(test_url, timeout=10)
        print(f"✅ BIM viewer with model ID accessible: {response.status_code}")
        
        if response.status_code == 200:
            content = response.text
            print(f"  Content length: {len(content)}")
            print(f"  Contains loadModelData: {'loadModelData' in content}")
            print(f"  Contains URLSearchParams: {'URLSearchParams' in content}")
            print(f"  Contains Authorization: {'Authorization' in content}")
        else:
            print(f"  Error response: {response.text}")
            
    except Exception as e:
        print(f"❌ BIM viewer with model ID error: {e}")
    
    # Step 4: Test the API endpoint directly
    print("\n🔌 Step 4: Testing API endpoint directly...")
    try:
        # First get a token
        login_response = requests.post(
            "http://localhost:8000/login",
            json={"username": "admin", "password": "admin123"},
            timeout=10
        )
        
        if login_response.status_code == 200:
            auth_data = login_response.json()
            token = auth_data.get('access_token')
            print(f"✅ Got auth token: {token[:20]}..." if token else "❌ No token")
            
            if token:
                # Test the API endpoint
                headers = {"Authorization": f"Bearer {token}"}
                model_id = "complex_1132"
                
                response = requests.get(
                    f"http://localhost:8000/api/bim/models/{model_id}",
                    headers=headers,
                    timeout=10
                )
                
                print(f"✅ API endpoint response: {response.status_code}")
                
                if response.status_code == 200:
                    data = response.json()
                    print(f"  Success: {data.get('success')}")
                    if data.get('success'):
                        model = data.get('model', {})
                        print(f"  Model ID: {model.get('model_id')}")
                        print(f"  Model name: {model.get('model_name')}")
                        print(f"  Has web_model: {bool(model.get('web_model'))}")
                else:
                    print(f"  Error response: {response.text}")
        else:
            print(f"❌ Login failed: {login_response.status_code}")
            
    except Exception as e:
        print(f"❌ API endpoint test error: {e}")

def test_model_id_extraction():
    """Test how the model ID is being extracted and passed"""
    print("\n🔍 Testing Model ID Extraction")
    print("=" * 50)
    
    # Test different model ID formats
    test_cases = [
        "complex_1132",
        "1132",
        "complex_1132_web_model",
        "complex_1132_georeferenced"
    ]
    
    for model_id in test_cases:
        print(f"\n📋 Testing model ID: {model_id}")
        
        try:
            # Test the API endpoint with this model ID
            login_response = requests.post(
                "http://localhost:8000/login",
                json={"username": "admin", "password": "admin123"},
                timeout=10
            )
            
            if login_response.status_code == 200:
                auth_data = login_response.json()
                token = auth_data.get('access_token')
                
                if token:
                    headers = {"Authorization": f"Bearer {token}"}
                    
                    response = requests.get(
                        f"http://localhost:8000/api/bim/models/{model_id}",
                        headers=headers,
                        timeout=10
                    )
                    
                    print(f"  Status: {response.status_code}")
                    
                    if response.status_code == 200:
                        data = response.json()
                        if data.get('success'):
                            model = data.get('model', {})
                            print(f"  ✅ Found model: {model.get('model_name')}")
                        else:
                            print(f"  ❌ API returned success=false")
                    else:
                        print(f"  ❌ HTTP {response.status_code}: {response.text}")
                else:
                    print(f"  ❌ No auth token")
            else:
                print(f"  ❌ Login failed")
                
        except Exception as e:
            print(f"  ❌ Error: {e}")

if __name__ == "__main__":
    print("🧪 BIM Modal Integration Debug")
    print("=" * 50)
    
    # Test the modal integration
    test_bim_modal_integration()
    
    # Test model ID extraction
    test_model_id_extraction()
    
    print("\n" + "=" * 50)
    print("🔍 Debug Summary:")
    print("1. Check if the modal is properly integrated")
    print("2. Verify the model ID is being passed correctly")
    print("3. Test the API endpoint with different model IDs")
    print("4. Check authentication token flow")
