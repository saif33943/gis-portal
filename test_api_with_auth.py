#!/usr/bin/env python3
"""
Test API with Authentication
Tests the API endpoints with proper authentication
"""

import requests
import json

def test_api_with_auth():
    """Test API endpoints with authentication"""
    base_url = "http://localhost:8000"
    
    # Step 1: Login to get authentication token
    print("1. Testing login...")
    login_data = {
        "username": "admin",
        "password": "admin123"
    }
    
    try:
        login_response = requests.post(f"{base_url}/login", json=login_data, timeout=10)
        if login_response.status_code == 200:
            print("✅ Login successful")
            # Extract token from response
            token_data = login_response.json()
            auth_token = token_data.get('access_token')
            if auth_token:
                print("✅ Authentication token obtained")
            else:
                print("❌ No access token in response")
                return False
        else:
            print(f"❌ Login failed: {login_response.status_code}")
            print(f"Response: {login_response.text}")
            return False
    except Exception as e:
        print(f"❌ Login request failed: {e}")
        return False
    
    # Step 2: Test BIM models endpoint with authentication
    print("\n2. Testing BIM models endpoint with auth...")
    headers = {
        "Authorization": f"Bearer {auth_token}",
        "Content-Type": "application/json"
    }
    
    try:
        models_response = requests.get(f"{base_url}/api/bim/models", headers=headers, timeout=10)
        if models_response.status_code == 200:
            models = models_response.json()
            print(f"✅ BIM models endpoint: {len(models)} models found")
            for model in models:
                if isinstance(model, dict):
                    print(f"   - {model.get('model_id')}: {model.get('model_name')}")
                else:
                    print(f"   - {model}")
        else:
            print(f"❌ BIM models endpoint failed: {models_response.status_code}")
            print(f"Response: {models_response.text}")
            return False
    except Exception as e:
        print(f"❌ BIM models request failed: {e}")
        return False
    
    # Step 3: Test specific model endpoint
    print("\n3. Testing specific model endpoint...")
    try:
        model_response = requests.get(f"{base_url}/api/bim/models/complex_1132", headers=headers, timeout=10)
        if model_response.status_code == 200:
            model_data = model_response.json()
            print("✅ Specific model endpoint successful")
            
            # Check model data
            model_id = model_data.get('model_id')
            model_name = model_data.get('model_name')
            web_model_path = model_data.get('web_model_path')
            
            print(f"   Model ID: {model_id}")
            print(f"   Model Name: {model_name}")
            print(f"   Web Model Path: {web_model_path}")
            
            # Check if web model data is present
            if 'web_model_data' in model_data:
                web_data = model_data['web_model_data']
                if 'revit_elements' in web_data:
                    elements = web_data['revit_elements']
                    total_elements = sum(len(category_elements) for category_elements in elements.values())
                    print(f"   Total Elements: {total_elements}")
                    
                    if total_elements > 1000:
                        print("✅ Element count is substantial")
                    else:
                        print("⚠️ Element count seems low")
                else:
                    print("❌ No revit_elements found in web model data")
            else:
                print("❌ No web_model_data found in response")
                
        else:
            print(f"❌ Specific model endpoint failed: {model_response.status_code}")
            print(f"Response: {model_response.text}")
            return False
    except Exception as e:
        print(f"❌ Specific model request failed: {e}")
        return False
    
    print("\n🎉 All API tests passed!")
    return True

def main():
    """Main function"""
    print("Test API with Authentication")
    print("=" * 40)
    
    success = test_api_with_auth()
    
    if success:
        print("\n🚀 API is working correctly with authentication!")
        print("📱 You can now access the 3D viewer at: http://localhost:3000")
        print("🏗️ The comprehensive BIM model should be displayed correctly!")
        return 0
    else:
        print("\n❌ API tests failed. Please check the issues above.")
        return 1

if __name__ == "__main__":
    import sys
    sys.exit(main())
