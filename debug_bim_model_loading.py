#!/usr/bin/env python3
"""
Debug BIM Model Loading Issues
Tests the complete flow from modal opening to model data retrieval
"""

import requests
import json
import time
from urllib.parse import urljoin

def test_bim_api_endpoints():
    """Test all BIM API endpoints to identify the issue"""
    base_url = "http://localhost:3000"
    
    print("=== Testing BIM API Endpoints ===")
    
    # Test 1: Check if BIM API is accessible
    try:
        response = requests.get(f"{base_url}/api/bim/viewer", timeout=5)
        print(f"✓ BIM API accessible: {response.status_code}")
    except Exception as e:
        print(f"✗ BIM API not accessible: {e}")
        return False
    
    # Test 2: Check models list endpoint
    try:
        response = requests.get(f"{base_url}/api/bim/models", timeout=5)
        print(f"✓ Models list endpoint: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"  Models found: {len(data.get('models', []))}")
            for model in data.get('models', []):
                print(f"    - {model.get('model_id')}: {model.get('model_name')}")
    except Exception as e:
        print(f"✗ Models list error: {e}")
    
    # Test 3: Test specific model endpoint (complex_1132)
    model_id = "complex_1132"
    try:
        response = requests.get(f"{base_url}/api/bim/models/{model_id}", timeout=5)
        print(f"✓ Model {model_id} endpoint: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"  Success: {data.get('success')}")
            if data.get('success'):
                model = data.get('model', {})
                print(f"  Model name: {model.get('model_name')}")
                print(f"  Web model path: {model.get('web_model_path')}")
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
        print(f"✗ Model {model_id} error: {e}")
    
    # Test 4: Test with authentication
    print("\n=== Testing with Authentication ===")
    
    # First, try to get auth token
    try:
        login_response = requests.post(f"{base_url}/api/auth/login", 
                                     json={"username": "admin", "password": "admin"},
                                     timeout=5)
        if login_response.status_code == 200:
            auth_data = login_response.json()
            token = auth_data.get('token')
            print(f"✓ Got auth token: {token[:20]}..." if token else "✗ No token in response")
            
            if token:
                # Test model endpoint with auth
                headers = {"Authorization": f"Bearer {token}"}
                response = requests.get(f"{base_url}/api/bim/models/{model_id}", 
                                      headers=headers, timeout=5)
                print(f"✓ Model {model_id} with auth: {response.status_code}")
                
                if response.status_code == 200:
                    data = response.json()
                    print(f"  Success: {data.get('success')}")
                    if data.get('success'):
                        model = data.get('model', {})
                        print(f"  Model name: {model.get('model_name')}")
                        print(f"  Has web_model: {bool(model.get('web_model'))}")
                else:
                    print(f"  Error response: {response.text}")
        else:
            print(f"✗ Login failed: {login_response.status_code}")
            
    except Exception as e:
        print(f"✗ Authentication test error: {e}")
    
    return True

def test_modal_url_construction():
    """Test the URL construction for the modal"""
    print("\n=== Testing Modal URL Construction ===")
    
    base_url = "http://localhost:3000"
    model_id = "complex_1132"
    token = "test_token_123"
    
    # Construct URL as done in openBIMModal
    bim_url = f"{base_url}/bim_viewer_standalone.html?model={model_id}&token={token}"
    print(f"✓ Constructed URL: {bim_url}")
    
    # Test if the standalone page is accessible
    try:
        response = requests.get(bim_url, timeout=5)
        print(f"✓ Standalone page accessible: {response.status_code}")
        if response.status_code == 200:
            content = response.text
            print(f"  Content length: {len(content)}")
            print(f"  Contains loadModelData: {'loadModelData' in content}")
            print(f"  Contains applyViewerConfig: {'applyViewerConfig' in content}")
            print(f"  Contains BufferGeometry: {'BufferGeometry' in content}")
        else:
            print(f"  Error response: {response.text}")
    except Exception as e:
        print(f"✗ Standalone page error: {e}")

def test_database_connection():
    """Test database connection and BIM data"""
    print("\n=== Testing Database Connection ===")
    
    try:
        import psycopg2
        from psycopg2.extras import RealDictCursor
        
        # Connect to database
        conn = psycopg2.connect(
            host="localhost",
            port="5432",
            database="gis_portal",
            user="postgres",
            password="postgres"
        )
        
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            # Check if bim_models table exists
            cur.execute("""
                SELECT EXISTS (
                    SELECT FROM information_schema.tables 
                    WHERE table_name = 'bim_models'
                );
            """)
            exists = cur.fetchone()['exists']
            print(f"✓ BIM models table exists: {exists}")
            
            if exists:
                # Check BIM models data
                cur.execute("SELECT * FROM bim_models LIMIT 5;")
                models = cur.fetchall()
                print(f"✓ Found {len(models)} BIM models in database")
                
                for model in models:
                    print(f"  - {model['model_id']}: {model['model_name']}")
                    print(f"    Web model path: {model['web_model_path']}")
                    print(f"    Conversion status: {model['conversion_status']}")
                    
                    # Check if web model file exists
                    if model['web_model_path']:
                        import os
                        file_path = os.path.join("converted_models", model['web_model_path'])
                        file_exists = os.path.exists(file_path)
                        print(f"    Web model file exists: {file_exists}")
                        
                        if file_exists:
                            try:
                                with open(file_path, 'r') as f:
                                    web_data = json.load(f)
                                print(f"    Web model valid JSON: {bool(web_data)}")
                                if web_data:
                                    print(f"    Has geometry: {bool(web_data.get('geometry'))}")
                                    print(f"    Has viewer_config: {bool(web_data.get('viewer_config'))}")
                            except Exception as e:
                                print(f"    Web model JSON error: {e}")
        
        conn.close()
        print("✓ Database connection closed")
        
    except Exception as e:
        print(f"✗ Database error: {e}")

def test_file_structure():
    """Test the file structure for BIM components"""
    print("\n=== Testing File Structure ===")
    
    import os
    
    # Check key files
    files_to_check = [
        "web/bim_viewer_standalone.html",
        "web/index.html",
        "server/bim_viewer_api.py",
        "converted_models/complex_1132_web_model.json"
    ]
    
    for file_path in files_to_check:
        exists = os.path.exists(file_path)
        print(f"{'✓' if exists else '✗'} {file_path}: {exists}")
        
        if exists:
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                print(f"  Size: {len(content)} bytes")
                
                if file_path.endswith('.html'):
                    print(f"  Contains loadModelData: {'loadModelData' in content}")
                    print(f"  Contains applyViewerConfig: {'applyViewerConfig' in content}")
                elif file_path.endswith('.json'):
                    try:
                        json_data = json.loads(content)
                        print(f"  Valid JSON: {bool(json_data)}")
                        if json_data:
                            print(f"  Has geometry: {bool(json_data.get('geometry'))}")
                            print(f"  Has viewer_config: {bool(json_data.get('viewer_config'))}")
                    except Exception as e:
                        print(f"  JSON error: {e}")
                        
            except Exception as e:
                print(f"  Read error: {e}")

def main():
    """Run all debugging tests"""
    print("🔍 BIM Model Loading Debug Script")
    print("=" * 50)
    
    # Test file structure first
    test_file_structure()
    
    # Test database connection
    test_database_connection()
    
    # Test API endpoints
    test_bim_api_endpoints()
    
    # Test modal URL construction
    test_modal_url_construction()
    
    print("\n" + "=" * 50)
    print("🔍 Debug Summary:")
    print("1. Check if all required files exist")
    print("2. Verify database has BIM model data")
    print("3. Test API endpoints for model retrieval")
    print("4. Verify authentication flow")
    print("5. Check URL construction for modal")

if __name__ == "__main__":
    main()
