#!/usr/bin/env python3
"""
Check API Response Structure
Check the actual API response structure to understand the data format
"""

import requests
import json

def check_api_response_structure():
    """Check the actual API response structure"""
    base_url = "http://localhost:8000"
    
    # Login to get token
    login_data = {
        "username": "admin",
        "password": "admin123"
    }
    
    login_response = requests.post(f"{base_url}/login", json=login_data, timeout=10)
    if login_response.status_code == 200:
        token_data = login_response.json()
        auth_token = token_data.get('access_token')
        
        headers = {
            "Authorization": f"Bearer {auth_token}",
            "Content-Type": "application/json"
        }
        
        # Test specific model endpoint
        print("Checking API response structure...")
        model_response = requests.get(f"{base_url}/api/bim/models/complex_1132", headers=headers, timeout=10)
        if model_response.status_code == 200:
            model_data = model_response.json()
            
            print(f"Response keys: {list(model_data.keys())}")
            
            # Check if web_model_data exists
            if 'web_model_data' in model_data:
                web_data = model_data['web_model_data']
                print(f"✅ web_model_data found")
                print(f"web_model_data keys: {list(web_data.keys())}")
                
                if 'revit_elements' in web_data:
                    elements = web_data['revit_elements']
                    total_elements = sum(len(category_elements) for category_elements in elements.values())
                    print(f"✅ revit_elements found: {total_elements} total elements")
                    
                    for category, category_elements in elements.items():
                        print(f"   - {category}: {len(category_elements)} elements")
                else:
                    print("❌ No revit_elements in web_model_data")
            else:
                print("❌ No web_model_data in response")
                
                # Check what's actually in the response
                print("Available keys in response:")
                for key, value in model_data.items():
                    if isinstance(value, dict):
                        print(f"   - {key}: {list(value.keys())}")
                    else:
                        print(f"   - {key}: {type(value)}")
                        
                # Check if the web model data is in a different key
                if 'web_model' in model_data:
                    print("✅ Found 'web_model' key instead of 'web_model_data'")
                    web_data = model_data['web_model']
                    if isinstance(web_data, dict):
                        print(f"web_model keys: {list(web_data.keys())}")
                        
                        if 'revit_elements' in web_data:
                            elements = web_data['revit_elements']
                            total_elements = sum(len(category_elements) for category_elements in elements.values())
                            print(f"✅ revit_elements found: {total_elements} total elements")
                        else:
                            print("❌ No revit_elements in web_model")
                    else:
                        print(f"web_model is {type(web_data)}: {web_data}")
        else:
            print(f"❌ API request failed: {model_response.status_code}")

if __name__ == "__main__":
    check_api_response_structure()
