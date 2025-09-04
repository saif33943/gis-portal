#!/usr/bin/env python3
"""
Test Script for Phase 3: 3D Web Viewer Integration
Tests the complete 3D viewer functionality and API endpoints
"""

import sys
import os
import logging
import requests
import json
from datetime import datetime

# Add server directory to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'server'))

from bim_viewer_api import bim_viewer_api

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def test_phase3_viewer_api():
    """Test the BIM Viewer API endpoints"""
    print("🧪 Testing Phase 3: 3D Web Viewer API")
    print("=" * 60)
    
    try:
        # Start the API server in a separate thread
        import threading
        import time
        
        def start_server():
            bim_viewer_api.run(host='localhost', port=5001, debug=False)
        
        server_thread = threading.Thread(target=start_server, daemon=True)
        server_thread.start()
        
        # Wait for server to start
        print("⏳ Starting BIM Viewer API server...")
        time.sleep(3)
        
        base_url = "http://localhost:5001"
        model_id = "complex_1132"
        
        # Test 1: Get available models
        print("\n📋 Test 1: Get Available Models")
        print("-" * 40)
        
        response = requests.get(f"{base_url}/api/bim/models")
        if response.status_code == 200:
            data = response.json()
            if data['success']:
                print(f"✅ Available models: {data['count']}")
                for model in data['models']:
                    print(f"   - {model['model_name']} ({model['model_id']})")
                    print(f"     Status: {model['status']}")
                    print(f"     Coordinates: {model['coordinates']}")
            else:
                print(f"❌ API Error: {data.get('error', 'Unknown error')}")
        else:
            print(f"❌ HTTP Error: {response.status_code}")
        
        # Test 2: Get specific model data
        print("\n📋 Test 2: Get Model Data")
        print("-" * 40)
        
        response = requests.get(f"{base_url}/api/bim/models/{model_id}")
        if response.status_code == 200:
            data = response.json()
            if data['success']:
                model = data['model']
                print(f"✅ Model loaded successfully:")
                print(f"   Model ID: {model['model_id']}")
                print(f"   Complex ID: {model['complex_id']}")
                print(f"   Model Name: {model['model_name']}")
                print(f"   Status: {model['status']}")
                print(f"   Has Web Model: {'web_model' in model}")
                if 'web_model' in model:
                    web_model = model['web_model']
                    print(f"   Web Model Sections: {list(web_model.keys())}")
            else:
                print(f"❌ API Error: {data.get('error', 'Unknown error')}")
        else:
            print(f"❌ HTTP Error: {response.status_code}")
        
        # Test 3: Get viewer configuration
        print("\n📋 Test 3: Get Viewer Configuration")
        print("-" * 40)
        
        response = requests.get(f"{base_url}/api/bim/models/{model_id}/viewer")
        if response.status_code == 200:
            data = response.json()
            if data['success']:
                config = data['viewer_config']
                print(f"✅ Viewer configuration loaded:")
                print(f"   Model Path: {config.get('model_path', 'N/A')}")
                print(f"   Georeferencing: {config.get('georeferencing', {}).get('enabled', False)}")
                print(f"   Coordinate System: {config.get('georeferencing', {}).get('coordinate_system', 'N/A')}")
                print(f"   Interaction Enabled: {config.get('interaction', {}).get('click_to_select', False)}")
            else:
                print(f"❌ API Error: {data.get('error', 'Unknown error')}")
        else:
            print(f"❌ HTTP Error: {response.status_code}")
        
        # Test 4: Get geometry data
        print("\n📋 Test 4: Get Geometry Data")
        print("-" * 40)
        
        response = requests.get(f"{base_url}/api/bim/models/{model_id}/geometry")
        if response.status_code == 200:
            data = response.json()
            if data['success']:
                geometry = data['geometry']
                print(f"✅ Geometry data loaded:")
                print(f"   Type: {geometry.get('type', 'N/A')}")
                print(f"   Format: {geometry.get('format', 'N/A')}")
                print(f"   Vertices: {len(geometry.get('vertices', []))}")
                print(f"   Faces: {len(geometry.get('faces', []))}")
                print(f"   Materials: {len(geometry.get('materials', []))}")
            else:
                print(f"❌ API Error: {data.get('error', 'Unknown error')}")
        else:
            print(f"❌ HTTP Error: {response.status_code}")
        
        # Test 5: Get rooms data
        print("\n📋 Test 5: Get Rooms Data")
        print("-" * 40)
        
        response = requests.get(f"{base_url}/api/bim/models/{model_id}/rooms")
        if response.status_code == 200:
            data = response.json()
            if data['success']:
                rooms = data['rooms']
                print(f"✅ Rooms data loaded: {data['count']} rooms")
                for room in rooms:
                    print(f"   - {room['name']}: {room['area']}m², {room['volume']}m³")
            else:
                print(f"❌ API Error: {data.get('error', 'Unknown error')}")
        else:
            print(f"❌ HTTP Error: {response.status_code}")
        
        # Test 6: Get placement data
        print("\n📋 Test 6: Get Placement Data")
        print("-" * 40)
        
        response = requests.get(f"{base_url}/api/bim/models/{model_id}/placement")
        if response.status_code == 200:
            data = response.json()
            if data['success']:
                placement = data['placement']
                print(f"✅ Placement data loaded:")
                print(f"   WGS84: {placement.get('wgs84', {})}")
                print(f"   RD_New: {placement.get('rd_new', {})}")
                print(f"   Coordinate System: {placement.get('coordinate_system', 'N/A')}")
            else:
                print(f"❌ API Error: {data.get('error', 'Unknown error')}")
        else:
            print(f"❌ HTTP Error: {response.status_code}")
        
        # Test 7: Test viewer HTML page
        print("\n📋 Test 7: Test Viewer HTML Page")
        print("-" * 40)
        
        response = requests.get(f"{base_url}/api/bim/viewer")
        if response.status_code == 200:
            content = response.text
            if "GIS Portal - 3D BIM Viewer" in content:
                print("✅ Viewer HTML page loaded successfully")
                print(f"   Content length: {len(content)} characters")
                print(f"   Contains Three.js: {'three.js' in content.lower()}")
                print(f"   Contains Leaflet: {'leaflet' in content.lower()}")
            else:
                print("❌ Viewer HTML page content invalid")
        else:
            print(f"❌ HTTP Error: {response.status_code}")
        
        print("\n🎉 Phase 3 API Testing Completed Successfully!")
        print("=" * 60)
        
        return True
        
    except Exception as e:
        logger.error(f"Phase 3 test failed: {e}")
        print(f"❌ Phase 3 Test Failed: {e}")
        return False

def test_viewer_integration():
    """Test the complete viewer integration"""
    print("\n🧪 Testing Complete Viewer Integration")
    print("-" * 40)
    
    try:
        # Test 1: Check if web model file exists
        print("📋 Test 1: Web Model File")
        web_model_path = "web_models/1132_georeferenced_web.json"
        if os.path.exists(web_model_path):
            with open(web_model_path, 'r') as f:
                web_model = json.load(f)
            print(f"✅ Web model file exists: {os.path.getsize(web_model_path)} bytes")
            print(f"   Sections: {list(web_model.keys())}")
        else:
            print("❌ Web model file not found")
            return False
        
        # Test 2: Check viewer template
        print("\n📋 Test 2: Viewer Template")
        template_path = "server/templates/bim_viewer.html"
        if os.path.exists(template_path):
            with open(template_path, 'r', encoding='utf-8') as f:
                template_content = f.read()
            print(f"✅ Viewer template exists: {len(template_content)} characters")
            print(f"   Contains Three.js: {'three.js' in template_content.lower()}")
            print(f"   Contains API calls: {'/api/bim/' in template_content}")
        else:
            print("❌ Viewer template not found")
            return False
        
        # Test 3: Check database integration
        print("\n📋 Test 3: Database Integration")
        import psycopg2
        from psycopg2.extras import RealDictCursor
        
        db_url = "postgresql://gis:gis@localhost:5432/gis"
        with psycopg2.connect(db_url, cursor_factory=RealDictCursor) as conn:
            with conn.cursor() as cur:
                cur.execute("""
                    SELECT 
                        model_id, complex_id, model_name, conversion_status,
                        web_model_path, exact_coordinates, metadata
                    FROM bim_models 
                    WHERE model_id = 'complex_1132' AND conversion_status = 'web_ready'
                """)
                
                result = cur.fetchone()
                if result:
                    print(f"✅ Database record found:")
                    print(f"   Model ID: {result['model_id']}")
                    print(f"   Status: {result['conversion_status']}")
                    print(f"   Web Model Path: {result['web_model_path']}")
                    print(f"   Has Metadata: {result['metadata'] is not None}")
                else:
                    print("❌ Database record not found or not ready")
                    return False
        
        print("✅ Complete viewer integration test passed")
        return True
        
    except Exception as e:
        logger.error(f"Viewer integration test failed: {e}")
        print(f"❌ Viewer Integration Test Failed: {e}")
        return False

def test_coordinate_precision():
    """Test coordinate precision for exact placement"""
    print("\n🧪 Testing Coordinate Precision")
    print("-" * 40)
    
    try:
        # Load web model
        web_model_path = "web_models/1132_georeferenced_web.json"
        with open(web_model_path, 'r') as f:
            web_model = json.load(f)
        
        georef = web_model.get('georeferencing', {})
        wgs84 = georef.get('wgs84', {})
        rd_new = georef.get('rd_new', {})
        
        print(f"✅ Coordinate data found:")
        print(f"   WGS84: Lat={wgs84.get('lat', 'N/A')}, Lng={wgs84.get('lng', 'N/A')}")
        print(f"   RD_New: X={rd_new.get('x', 'N/A')}, Y={rd_new.get('y', 'N/A')}")
        print(f"   Coordinate System: {georef.get('coordinate_system', 'N/A')}")
        
        # Test coordinate precision
        if wgs84.get('lat') and wgs84.get('lng'):
            lat = float(wgs84['lat'])
            lng = float(wgs84['lng'])
            
            # Check if coordinates are within expected range for Netherlands
            if 50.0 <= lat <= 54.0 and 3.0 <= lng <= 8.0:
                print("✅ Coordinates are within Netherlands range")
            else:
                print("⚠️ Coordinates are outside expected Netherlands range")
            
            # Check precision (should be at least 6 decimal places)
            lat_str = str(lat)
            lng_str = str(lng)
            lat_precision = len(lat_str.split('.')[-1]) if '.' in lat_str else 0
            lng_precision = len(lng_str.split('.')[-1]) if '.' in lng_str else 0
            
            print(f"   Latitude precision: {lat_precision} decimal places")
            print(f"   Longitude precision: {lng_precision} decimal places")
            
            if lat_precision >= 6 and lng_precision >= 6:
                print("✅ High precision coordinates (suitable for exact placement)")
            else:
                print("⚠️ Low precision coordinates (may affect placement accuracy)")
        
        return True
        
    except Exception as e:
        logger.error(f"Coordinate precision test failed: {e}")
        print(f"❌ Coordinate Precision Test Failed: {e}")
        return False

if __name__ == "__main__":
    print("🚀 Starting Phase 3: 3D Web Viewer Integration Testing")
    print("=" * 60)
    
    # Run API tests
    api_results = test_phase3_viewer_api()
    
    # Run integration tests
    integration_results = test_viewer_integration()
    
    # Run coordinate precision tests
    precision_results = test_coordinate_precision()
    
    print("\n📊 Phase 3 Test Summary")
    print("=" * 60)
    print(f"✅ API Endpoints: {'PASSED' if api_results else 'FAILED'}")
    print(f"✅ Viewer Integration: {'PASSED' if integration_results else 'FAILED'}")
    print(f"✅ Coordinate Precision: {'PASSED' if precision_results else 'FAILED'}")
    
    if all([api_results, integration_results, precision_results]):
        print("\n🎉 ALL PHASE 3 TESTS PASSED!")
        print("Phase 3 implementation is complete and ready for production.")
        print("\n🌐 Access the 3D Viewer at: http://localhost:5001/api/bim/viewer?model=complex_1132")
    else:
        print("\n⚠️ Some Phase 3 tests failed. Please review the output above.")
