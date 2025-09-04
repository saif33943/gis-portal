#!/usr/bin/env python3
"""
Debug Full API Response
Debug the full API response to see exactly what's being returned
"""

import requests
import json

def debug_full_api_response():
    """Debug the full API response"""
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
        print("Debugging full API response...")
        model_response = requests.get(f"{base_url}/api/bim/models/complex_1132", headers=headers, timeout=10)
        if model_response.status_code == 200:
            model_data = model_response.json()
            
            print("Full API Response Structure:")
            print(json.dumps(model_data, indent=2))
            
            # Check the model structure
            if 'model' in model_data:
                model = model_data['model']
                print(f"\nModel keys: {list(model.keys())}")
                
                # Check if web_model exists in the model
                if 'web_model' in model:
                    web_model = model['web_model']
                    print(f"✅ web_model found in model")
                    print(f"web_model type: {type(web_model)}")
                    
                    if isinstance(web_model, dict):
                        print(f"web_model keys: {list(web_model.keys())}")
                        
                        if 'revit_elements' in web_model:
                            elements = web_model['revit_elements']
                            total_elements = sum(len(category_elements) for category_elements in elements.values())
                            print(f"✅ revit_elements found: {total_elements} total elements")
                            
                            for category, category_elements in elements.items():
                                print(f"   - {category}: {len(category_elements)} elements")
                        else:
                            print("❌ No revit_elements in web_model")
                    else:
                        print(f"web_model content: {web_model}")
                else:
                    print("❌ No web_model in model")
                    
                    # Check what's in the model
                    for key, value in model.items():
                        print(f"   - {key}: {type(value)}")
        else:
            print(f"❌ API request failed: {model_response.status_code}")

if __name__ == "__main__":
    debug_full_api_response()
