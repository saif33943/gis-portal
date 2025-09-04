#!/usr/bin/env python3
"""
Debug API Response
Debug the actual API response format
"""

import requests
import json

def debug_api_response():
    """Debug the API response format"""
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
        
        # Test BIM models endpoint
        print("1. Testing BIM models endpoint...")
        models_response = requests.get(f"{base_url}/api/bim/models", headers=headers, timeout=10)
        print(f"Status: {models_response.status_code}")
        print(f"Response: {json.dumps(models_response.json(), indent=2)}")
        
        # Test specific model endpoint
        print("\n2. Testing specific model endpoint...")
        model_response = requests.get(f"{base_url}/api/bim/models/complex_1132", headers=headers, timeout=10)
        print(f"Status: {model_response.status_code}")
        print(f"Response: {json.dumps(model_response.json(), indent=2)}")

if __name__ == "__main__":
    debug_api_response()
