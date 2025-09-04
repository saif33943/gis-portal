#!/usr/bin/env python3
"""
Comprehensive NLP Test Script
Tests all NLP functionalities in the GIS Portal
"""

import requests
import json
import time

BASE_URL = "http://localhost:8000"

def login():
    """Login and get JWT token"""
    print("🔐 Logging in...")
    
    login_data = {
        "username": "admin",
        "password": "admin123"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/login", json=login_data)
        response.raise_for_status()
        
        data = response.json()
        token = data.get('access_token')
        
        if token:
            print("✅ Login successful")
            return token
        else:
            print("❌ No token received")
            return None
            
    except Exception as e:
        print(f"❌ Login failed: {e}")
        return None

def make_request(endpoint, data, token, test_name):
    """Make authenticated request"""
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    
    try:
        response = requests.post(f"{BASE_URL}{endpoint}", json=data, headers=headers)
        
        if response.status_code == 200:
            result = response.json()
            features = result.get('features', [])
            print(f"✅ {test_name}: {len(features)} results")
            
            # Show first result details
            if features:
                first_feature = features[0]
                props = first_feature.get('properties', {})
                print(f"   📍 Sample: {props.get('name', props.get('address', props.get('pand_id', 'N/A')))}")
            
            return True
        else:
            print(f"❌ {test_name}: HTTP {response.status_code} - {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ {test_name}: Error - {e}")
        return False

def test_general_search(token):
    """Test general NLP search"""
    print("\n🔍 Testing General NLP Search...")
    
    tests = [
        ("/search", {"query": "pand"}, "PAND Search"),
        ("/search", {"query": "gebouw"}, "Building Search"),
        ("/search", {"query": "buitenruimte"}, "Outdoor Space Search"),
        ("/search", {"query": "complex 1132"}, "Complex Search"),
        ("/search", {"query": "bouwblok"}, "Bouwblok Search"),
    ]
    
    success_count = 0
    for endpoint, data, test_name in tests:
        if make_request(endpoint, data, token, test_name):
            success_count += 1
    
    return success_count, len(tests)

def test_direction_search(token):
    """Test directional search"""
    print("\n🧭 Testing Directional Search...")
    
    tests = [
        ("/direction-search", {"query": "north-east private buitenruimte"}, "North-East Search"),
        ("/direction-search", {"query": "south-west private buitenruimte"}, "South-West Search"),
        ("/direction-search", {"query": "north private buitenruimte"}, "North Search"),
        ("/direction-search", {"query": "east private buitenruimte"}, "East Search"),
    ]
    
    success_count = 0
    for endpoint, data, test_name in tests:
        if make_request(endpoint, data, token, test_name):
            success_count += 1
    
    return success_count, len(tests)

def test_address_search(token):
    """Test address-based search"""
    print("\n🏠 Testing Address Search...")
    
    tests = [
        ("/address-search", {"query": "Jaagmeent"}, "Street Name Search"),
        ("/address-search", {"query": "Jaagmeent 15"}, "Address Search"),
        ("/address-search", {"query": "1312AB"}, "Postal Code Search"),
        ("/address-search", {"query": "Almere Haven"}, "City Search"),
    ]
    
    success_count = 0
    for endpoint, data, test_name in tests:
        if make_request(endpoint, data, token, test_name):
            success_count += 1
    
    return success_count, len(tests)

def test_street_search(token):
    """Test street-specific search"""
    print("\n🛣️ Testing Street Search...")
    
    tests = [
        ("/street-search", {"query": "Jaagmeent"}, "Jaagmeent Street"),
        ("/street-search", {"query": "straat"}, "Street Term"),
        ("/street-search", {"query": "weg"}, "Weg Term"),
    ]
    
    success_count = 0
    for endpoint, data, test_name in tests:
        if make_request(endpoint, data, token, test_name):
            success_count += 1
    
    return success_count, len(tests)

def test_postal_search(token):
    """Test postal code search"""
    print("\n📮 Testing Postal Code Search...")
    
    tests = [
        ("/postal-search", {"query": "1312AB"}, "Postal Code 1312AB"),
        ("/postal-search", {"query": "1312 AB"}, "Postal Code with Space"),
    ]
    
    success_count = 0
    for endpoint, data, test_name in tests:
        if make_request(endpoint, data, token, test_name):
            success_count += 1
    
    return success_count, len(tests)

def test_neighborhood_search(token):
    """Test neighborhood search"""
    print("\n🏘️ Testing Neighborhood Search...")
    
    tests = [
        ("/neighborhood-search", {"query": "complex 1132"}, "Complex 1132"),
        ("/neighborhood-search", {"query": "bouwblok A"}, "Bouwblok A"),
        ("/neighborhood-search", {"query": "almere haven"}, "Almere Haven"),
    ]
    
    success_count = 0
    for endpoint, data, test_name in tests:
        if make_request(endpoint, data, token, test_name):
            success_count += 1
    
    return success_count, len(tests)

def test_search_suggestions(token):
    """Test search suggestions"""
    print("\n💡 Testing Search Suggestions...")
    
    try:
        headers = {"Authorization": f"Bearer {token}"}
        response = requests.get(f"{BASE_URL}/search-suggestions/jaag", headers=headers)
        
        if response.status_code == 200:
            suggestions = response.json()
            print(f"✅ Search Suggestions: {len(suggestions)} suggestions")
            if suggestions and isinstance(suggestions, list):
                sample = suggestions[:3] if len(suggestions) >= 3 else suggestions
                print(f"   📝 Sample: {sample}")
            return True
        else:
            print(f"❌ Search Suggestions: HTTP {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Search Suggestions: Error - {e}")
        return False

def test_data_endpoints(token):
    """Test data loading endpoints"""
    print("\n📊 Testing Data Endpoints...")
    
    endpoints = [
        ("/pand-gebieden", "PAND Data"),
        ("/vbo-objects", "VBO Data"),
        ("/real-pand-data", "Real PAND Data"),
        ("/real-vhe-data", "Real VHE Data"),
    ]
    
    success_count = 0
    for endpoint, test_name in endpoints:
        try:
            headers = {"Authorization": f"Bearer {token}"}
            response = requests.get(f"{BASE_URL}{endpoint}", headers=headers)
            
            if response.status_code == 200:
                data = response.json()
                features = data.get('features', [])
                print(f"✅ {test_name}: {len(features)} features")
                success_count += 1
            else:
                print(f"❌ {test_name}: HTTP {response.status_code}")
                
        except Exception as e:
            print(f"❌ {test_name}: Error - {e}")
    
    return success_count, len(endpoints)

def main():
    print("🧪 Comprehensive NLP Test Suite")
    print("=" * 50)
    
    # Login
    token = login()
    if not token:
        print("❌ Cannot proceed without authentication")
        return
    
    # Test all functionalities
    results = {}
    
    # General search
    results['general'] = test_general_search(token)
    
    # Direction search
    results['direction'] = test_direction_search(token)
    
    # Address search
    results['address'] = test_address_search(token)
    
    # Street search
    results['street'] = test_street_search(token)
    
    # Postal search
    results['postal'] = test_postal_search(token)
    
    # Neighborhood search
    results['neighborhood'] = test_neighborhood_search(token)
    
    # Search suggestions
    results['suggestions'] = (1 if test_search_suggestions(token) else 0, 1)
    
    # Data endpoints
    results['data'] = test_data_endpoints(token)
    
    # Summary
    print("\n" + "=" * 50)
    print("📋 TEST SUMMARY")
    print("=" * 50)
    
    total_tests = 0
    total_passed = 0
    
    for category, (passed, total) in results.items():
        percentage = (passed / total * 100) if total > 0 else 0
        status = "✅ PASS" if passed == total else "❌ FAIL"
        print(f"{category.upper():15} {passed}/{total} {status} ({percentage:.1f}%)")
        total_tests += total
        total_passed += passed
    
    overall_percentage = (total_passed / total_tests * 100) if total_tests > 0 else 0
    overall_status = "✅ ALL TESTS PASSED" if total_passed == total_tests else "❌ SOME TESTS FAILED"
    
    print("-" * 50)
    print(f"OVERALL        {total_passed}/{total_tests} {overall_status} ({overall_percentage:.1f}%)")
    
    if overall_percentage >= 80:
        print("\n🎉 NLP system is working well!")
    elif overall_percentage >= 60:
        print("\n⚠️  NLP system has some issues but is mostly functional")
    else:
        print("\n❌ NLP system has significant issues")

if __name__ == "__main__":
    main()
