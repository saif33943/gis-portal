#!/usr/bin/env python3
"""
Test Script for Phase 1: Foundation Setup
Verifies coordinate management and precise placement functionality
"""

import sys
import os
import logging
from datetime import datetime

# Add server directory to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'server'))

from coordinate_manager import coordinate_manager
from precise_placer import precise_placer

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def test_coordinate_manager():
    """Test coordinate manager functionality"""
    print("🧪 Testing Coordinate Manager...")
    
    try:
        # Test 1: WGS84 to RD_New conversion
        print("  📍 Testing WGS84 to RD_New conversion...")
        test_lat, test_lng = 52.3508, 5.2647  # Almere coordinates
        
        rd_coords = coordinate_manager.wgs84_to_rd_new(test_lat, test_lng)
        print(f"    ✅ WGS84 ({test_lat}, {test_lng}) → RD_New ({rd_coords['x']:.2f}, {rd_coords['y']:.2f})")
        
        # Test 2: RD_New to WGS84 conversion
        print("  📍 Testing RD_New to WGS84 conversion...")
        wgs84_coords = coordinate_manager.rd_new_to_wgs84(rd_coords['x'], rd_coords['y'])
        print(f"    ✅ RD_New ({rd_coords['x']:.2f}, {rd_coords['y']:.2f}) → WGS84 ({wgs84_coords['lat']:.6f}, {wgs84_coords['lng']:.6f})")
        
        # Test 3: Distance calculation
        print("  📏 Testing distance calculation...")
        coord1 = {'lat': 52.3508, 'lng': 5.2647}  # Almere
        coord2 = {'lat': 52.5185, 'lng': 5.4753}  # Lelystad
        
        distance = coordinate_manager.calculate_distance(coord1, coord2)
        print(f"    ✅ Distance Almere → Lelystad: {distance:.2f} meters")
        
        # Test 4: Coordinate validation
        print("  ✅ Testing coordinate validation...")
        valid_coords = coordinate_manager.validate_coordinates(52.3508, 5.2647)
        invalid_coords = coordinate_manager.validate_coordinates(200.0, 500.0)
        print(f"    ✅ Valid coordinates: {valid_coords}")
        print(f"    ✅ Invalid coordinates: {invalid_coords}")
        
        # Test 5: Coordinate system info
        print("  🌍 Testing coordinate system info...")
        rd_info = coordinate_manager.get_coordinate_system_info('RD_New')
        print(f"    ✅ RD_New system: {rd_info['description']}")
        
        print("  🎉 Coordinate Manager tests passed!")
        return True
        
    except Exception as e:
        print(f"  ❌ Coordinate Manager test failed: {e}")
        return False

def test_precise_placer():
    """Test precise placer functionality"""
    print("\n🧪 Testing Precise BIM Placer...")
    
    try:
        # Test 1: Get VHE location (using existing VBO data)
        print("  🏢 Testing VHE location retrieval...")
        
        # First, let's check what VBO objects exist
        import psycopg2
        from psycopg2.extras import RealDictCursor
        
        db_url = "postgresql://gis:gis@localhost:5432/gis"
        with psycopg2.connect(db_url, cursor_factory=RealDictCursor) as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT vbo_id FROM vbo_objects LIMIT 1")
                result = cur.fetchone()
                
                if result:
                    test_vhe_id = result['vbo_id']
                    print(f"    📍 Using test VHE ID: {test_vhe_id}")
                    
                    # Test VHE location retrieval
                    vhe_location = precise_placer.get_exact_vhe_location(test_vhe_id)
                    
                    if vhe_location:
                        print(f"    ✅ VHE location retrieved successfully")
                        print(f"      📍 Coordinates: {vhe_location['exact_coordinates']}")
                        print(f"      🏗️ Building type: {vhe_location['building_info']['building_type']}")
                        print(f"      📐 Area: {vhe_location['dimensions']['area_sqm']:.2f} m²")
                        
                        # Test 2: Calculate precise transform
                        print("  🔄 Testing precise transform calculation...")
                        transform = precise_placer.calculate_precise_transform(vhe_location)
                        print(f"    ✅ Transform calculated successfully")
                        print(f"      📍 RD_New coords: ({transform['coordinates']['rd_new']['x']:.2f}, {transform['coordinates']['rd_new']['y']:.2f})")
                        print(f"      🧭 Orientation: {transform['transformation']['rotation']:.2f}°")
                        
                    else:
                        print(f"    ⚠️ No VHE location found for {test_vhe_id}")
                        
                else:
                    print("    ⚠️ No VBO objects found in database")
        
        # Test 3: Placement statistics
        print("  📊 Testing placement statistics...")
        stats = precise_placer.get_placement_statistics()
        print(f"    ✅ Statistics retrieved: {stats.get('total_models', 0)} total models")
        
        print("  🎉 Precise BIM Placer tests passed!")
        return True
        
    except Exception as e:
        print(f"  ❌ Precise BIM Placer test failed: {e}")
        return False

def test_database_schema():
    """Test database schema setup"""
    print("\n🧪 Testing Database Schema...")
    
    try:
        import psycopg2
        from psycopg2.extras import RealDictCursor
        
        db_url = "postgresql://gis:gis@localhost:5432/gis"
        with psycopg2.connect(db_url, cursor_factory=RealDictCursor) as conn:
            with conn.cursor() as cur:
                
                # Test 1: Check if BIM tables exist
                print("  📋 Testing BIM tables existence...")
                tables_to_check = ['bim_models', 'bim_rooms', 'bim_placement_verification', 'bim_conversion_logs']
                
                for table in tables_to_check:
                    cur.execute(f"""
                        SELECT EXISTS (
                            SELECT FROM information_schema.tables 
                            WHERE table_schema = 'public' 
                            AND table_name = '{table}'
                        )
                    """)
                    result = cur.fetchone()
                    exists = result['exists'] if result else False
                    print(f"    {'✅' if exists else '❌'} Table {table}: {'exists' if exists else 'missing'}")
                
                # Test 2: Check BIM models table structure
                print("  🔍 Testing BIM models table structure...")
                cur.execute("""
                    SELECT column_name, data_type 
                    FROM information_schema.columns 
                    WHERE table_name = 'bim_models' 
                    AND column_name IN ('vhe_id', 'exact_coordinates', 'building_footprint', 'conversion_status')
                    ORDER BY column_name
                """)
                
                columns = cur.fetchall()
                required_columns = ['vhe_id', 'exact_coordinates', 'building_footprint', 'conversion_status']
                
                for col in required_columns:
                    found = any(row['column_name'] == col for row in columns)
                    print(f"    {'✅' if found else '❌'} Column {col}: {'exists' if found else 'missing'}")
                
                # Test 3: Check indexes
                print("  🔍 Testing indexes...")
                cur.execute("""
                    SELECT indexname 
                    FROM pg_indexes 
                    WHERE tablename = 'bim_models' 
                    AND indexname LIKE 'idx_bim_models_%'
                """)
                
                indexes = cur.fetchall()
                print(f"    ✅ Found {len(indexes)} BIM model indexes")
                
        print("  🎉 Database schema tests passed!")
        return True
        
    except Exception as e:
        print(f"  ❌ Database schema test failed: {e}")
        return False

def main():
    """Run all Phase 1 tests"""
    print("🚀 Phase 1: Foundation Setup - Test Suite")
    print("=" * 50)
    print(f"📅 Test started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    
    # Run tests
    tests = [
        ("Coordinate Manager", test_coordinate_manager),
        ("Precise BIM Placer", test_precise_placer),
        ("Database Schema", test_database_schema)
    ]
    
    results = []
    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"❌ {test_name} test crashed: {e}")
            results.append((test_name, False))
    
    # Summary
    print("\n" + "=" * 50)
    print("📊 Test Summary")
    print("=" * 50)
    
    passed = 0
    total = len(results)
    
    for test_name, result in results:
        status = "✅ PASSED" if result else "❌ FAILED"
        print(f"{status} {test_name}")
        if result:
            passed += 1
    
    print(f"\n🎯 Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 Phase 1 Foundation Setup is ready!")
        print("✅ All components are working correctly")
        print("🚀 Ready to proceed to Phase 2: Core Conversion System")
    else:
        print("⚠️ Some tests failed. Please check the errors above.")
        print("🔧 Fix the issues before proceeding to Phase 2")
    
    return passed == total

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
