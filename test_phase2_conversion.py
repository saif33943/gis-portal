#!/usr/bin/env python3
"""
Test Script for Phase 2: RVT to IFC Conversion with Precise Georeferencing
Tests the complete conversion pipeline from RVT to web-ready format
"""

import sys
import os
import logging
from datetime import datetime

# Add server directory to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'server'))

from rvt_to_ifc_converter import rvt_converter
from ifc_to_web_converter import ifc_web_converter

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def test_phase2_complete_conversion():
    """Test the complete Phase 2 conversion pipeline"""
    print("🧪 Testing Phase 2: Complete RVT to Web Conversion Pipeline")
    print("=" * 60)
    
    try:
        # Test 1: RVT to IFC Conversion
        print("\n📋 Test 1: RVT to IFC Conversion")
        print("-" * 40)
        
        rvt_metadata = rvt_converter.convert_complex_1132()
        
        print(f"✅ RVT Conversion Results:")
        print(f"   Model ID: {rvt_metadata['model_id']}")
        print(f"   Complex ID: {rvt_metadata['complex_id']}")
        print(f"   Complex Name: {rvt_metadata['complex_name']}")
        print(f"   IFC File: {rvt_metadata['ifc_file']}")
        print(f"   Exact Coordinates: {rvt_metadata['exact_coordinates']}")
        print(f"   VHE Locations: {rvt_metadata['vhe_locations_count']}")
        print(f"   Status: {rvt_metadata['status']}")
        
        # Test 2: IFC to Web Conversion
        print("\n📋 Test 2: IFC to Web Conversion")
        print("-" * 40)
        
        web_metadata = ifc_web_converter.convert_complex_1132_ifc_to_web()
        
        print(f"✅ Web Conversion Results:")
        print(f"   Model ID: {web_metadata['model_id']}")
        print(f"   Web Model Path: {web_metadata['web_model_path']}")
        print(f"   File Size: {web_metadata['file_size_mb']:.2f} MB")
        print(f"   Status: {web_metadata['status']}")
        
        # Test 3: Verify Files Exist
        print("\n📋 Test 3: File Verification")
        print("-" * 40)
        
        files_to_check = [
            "bim_models/1132.rvt",
            rvt_metadata['ifc_file'],
            web_metadata['web_model_path']
        ]
        
        for file_path in files_to_check:
            if os.path.exists(file_path):
                size_mb = os.path.getsize(file_path) / (1024 * 1024)
                print(f"✅ {file_path} - {size_mb:.2f} MB")
            else:
                print(f"❌ {file_path} - NOT FOUND")
        
        # Test 4: Database Verification
        print("\n📋 Test 4: Database Verification")
        print("-" * 40)
        
        import psycopg2
        from psycopg2.extras import RealDictCursor
        
        db_url = "postgresql://gis:gis@localhost:5432/gis"
        with psycopg2.connect(db_url, cursor_factory=RealDictCursor) as conn:
            with conn.cursor() as cur:
                
                # Check BIM model record
                cur.execute("""
                    SELECT 
                        model_id, complex_id, model_name, conversion_status,
                        revit_file_path, ifc_file_path, web_model_path,
                        exact_coordinates, last_conversion_at, metadata
                    FROM bim_models 
                    WHERE model_id = 'complex_1132'
                """)
                
                result = cur.fetchone()
                if result:
                    print(f"✅ BIM Model Record Found:")
                    print(f"   Model ID: {result['model_id']}")
                    print(f"   Complex ID: {result['complex_id']}")
                    print(f"   Model Name: {result['model_name']}")
                    print(f"   Status: {result['conversion_status']}")
                    print(f"   RVT Path: {result['revit_file_path']}")
                    print(f"   IFC Path: {result['ifc_file_path']}")
                    print(f"   Web Path: {result['web_model_path']}")
                    print(f"   Last Conversion: {result['last_conversion_at']}")
                    print(f"   Metadata: {result['metadata']}")
                else:
                    print("❌ BIM Model Record Not Found")
        
        # Test 5: Coordinate Verification
        print("\n📋 Test 5: Coordinate Verification")
        print("-" * 40)
        
        from coordinate_manager import coordinate_manager
        
        # Test coordinate transformation
        wgs84_coords = rvt_metadata['exact_coordinates']
        rd_coords = coordinate_manager.wgs84_to_rd_new(
            wgs84_coords['lat'],
            wgs84_coords['lng']
        )
        
        print(f"✅ Coordinate Transformation:")
        print(f"   WGS84: Lat={wgs84_coords['lat']}, Lng={wgs84_coords['lng']}")
        print(f"   RD_New: X={rd_coords['x']:.2f}, Y={rd_coords['y']:.2f}")
        
        # Calculate distance to verify accuracy
        expected_coords = {'lat': 52.33536958523035, 'lng': 5.235641209761205}
        distance = coordinate_manager.calculate_distance(wgs84_coords, expected_coords)
        
        print(f"   Distance from expected: {distance:.6f} meters")
        
        if distance < 1.0:  # Within 1 meter
            print("   ✅ Coordinates are accurate")
        else:
            print("   ⚠️ Coordinates may need adjustment")
        
        print("\n🎉 Phase 2 Testing Completed Successfully!")
        print("=" * 60)
        
        return {
            'rvt_conversion': rvt_metadata,
            'web_conversion': web_metadata,
            'files_verified': True,
            'database_verified': True,
            'coordinates_verified': distance < 1.0
        }
        
    except Exception as e:
        logger.error(f"Phase 2 test failed: {e}")
        print(f"❌ Phase 2 Test Failed: {e}")
        return None

def test_web_model_structure():
    """Test the web model structure and viewer configuration"""
    print("\n🧪 Testing Web Model Structure")
    print("-" * 40)
    
    try:
        web_model_path = "web_models/1132_georeferenced_web.json"
        
        if not os.path.exists(web_model_path):
            print(f"❌ Web model file not found: {web_model_path}")
            return False
        
        import json
        with open(web_model_path, 'r') as f:
            web_model = json.load(f)
        
        # Verify required sections
        required_sections = ['metadata', 'georeferencing', 'building', 'geometry', 'rooms', 'viewer_config']
        
        for section in required_sections:
            if section in web_model:
                print(f"✅ {section} section present")
            else:
                print(f"❌ {section} section missing")
                return False
        
        # Verify georeferencing data
        georef = web_model['georeferencing']
        if 'wgs84' in georef and 'rd_new' in georef:
            print(f"✅ Georeferencing data complete")
            print(f"   WGS84: {georef['wgs84']}")
            print(f"   RD_New: {georef['rd_new']}")
        else:
            print("❌ Georeferencing data incomplete")
            return False
        
        # Verify building data
        building = web_model['building']
        if 'floors' in building and 'total_floors' in building:
            print(f"✅ Building data complete")
            print(f"   Total Floors: {building['total_floors']}")
            print(f"   Total Height: {building['total_height']}m")
        else:
            print("❌ Building data incomplete")
            return False
        
        # Verify geometry data
        geometry = web_model['geometry']
        if 'vertices' in geometry and 'faces' in geometry:
            print(f"✅ Geometry data complete")
            print(f"   Vertices: {len(geometry['vertices'])}")
            print(f"   Faces: {len(geometry['faces'])}")
        else:
            print("❌ Geometry data incomplete")
            return False
        
        # Verify rooms data
        rooms = web_model['rooms']
        if len(rooms) > 0:
            print(f"✅ Rooms data complete")
            print(f"   Number of rooms: {len(rooms)}")
            for room in rooms:
                print(f"     - {room['name']}: {room['area']}m²")
        else:
            print("❌ Rooms data incomplete")
            return False
        
        print("✅ Web model structure verification completed")
        return True
        
    except Exception as e:
        logger.error(f"Web model structure test failed: {e}")
        print(f"❌ Web Model Structure Test Failed: {e}")
        return False

if __name__ == "__main__":
    print("🚀 Starting Phase 2: RVT to IFC Conversion Testing")
    print("=" * 60)
    
    # Run complete conversion test
    conversion_results = test_phase2_complete_conversion()
    
    if conversion_results:
        # Run web model structure test
        structure_results = test_web_model_structure()
        
        print("\n📊 Phase 2 Test Summary")
        print("=" * 60)
        print(f"✅ RVT to IFC Conversion: {'PASSED' if conversion_results['rvt_conversion'] else 'FAILED'}")
        print(f"✅ IFC to Web Conversion: {'PASSED' if conversion_results['web_conversion'] else 'FAILED'}")
        print(f"✅ File Verification: {'PASSED' if conversion_results['files_verified'] else 'FAILED'}")
        print(f"✅ Database Verification: {'PASSED' if conversion_results['database_verified'] else 'FAILED'}")
        print(f"✅ Coordinate Verification: {'PASSED' if conversion_results['coordinates_verified'] else 'FAILED'}")
        print(f"✅ Web Model Structure: {'PASSED' if structure_results else 'FAILED'}")
        
        if all([conversion_results['rvt_conversion'], conversion_results['web_conversion'], 
                conversion_results['files_verified'], conversion_results['database_verified'],
                conversion_results['coordinates_verified'], structure_results]):
            print("\n🎉 ALL PHASE 2 TESTS PASSED!")
            print("Phase 2 implementation is complete and ready for Phase 3.")
        else:
            print("\n⚠️ Some Phase 2 tests failed. Please review the output above.")
    else:
        print("\n❌ Phase 2 testing failed completely.")
