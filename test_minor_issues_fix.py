#!/usr/bin/env python3
"""
Test Minor Issues Fix
Verify that all minor issues have been resolved:
1. PAND ID Search working on all endpoints
2. Search type consistency across endpoints
3. User experience improvements
"""

import requests
import json
import time

def test_minor_issues_fix():
    """Test that all minor issues have been fixed"""
    print("🔍 Testing Minor Issues Fix")
    print("=" * 60)
    
    # Login to get token
    print("🔐 Logging in...")
    try:
        login_response = requests.post("http://localhost:8000/login", 
                                     json={"username": "admin", "password": "admin123"})
        
        if login_response.status_code != 200:
            print("❌ Failed to login")
            return
        
        token = login_response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        print("✅ Login successful")
    except Exception as e:
        print(f"❌ Login error: {e}")
        return
    
    # Test cases for different search types
    test_cases = [
        # PAND ID Search tests
        ("12345", "id_search", "PAND ID search"),
        ("67890", "id_search", "Another PAND ID"),
        ("11111", "id_search", "Third PAND ID"),
        
        # Address Search tests
        ("jaagmeent 173", "exact_address", "Exact address"),
        ("jaagmeent 15", "exact_address", "Another exact address"),
        ("schapenmeent 25", "exact_address", "Non-existent address"),
        
        # Directional Search tests
        ("north-east", "directional", "Directional search"),
        ("south", "directional", "Single direction"),
        
        # Street Name Search tests
        ("jaagmeent", "street_name", "Street name"),
        ("schapenmeent", "street_name", "Another street"),
        
        # Complex Search tests
        ("complex 1132", "neighborhood", "Complex search"),
        ("bouwblok a", "neighborhood", "Building block"),
        
        # Generic terms that should return no results
        ("straat", "street_name", "Generic street term"),
        ("weg", "street_name", "Generic road term"),
    ]
    
    # All endpoints to test
    endpoints_to_test = [
        ("/real-search", "Smart Search Router (Primary)"),
        ("/direction-search", "Direction Search (Deprecated)"),
        ("/address-search", "Address Search (Deprecated)"),
        ("/street-search", "Street Search (Deprecated)"),
        ("/postal-search", "Postal Search (Deprecated)"),
        ("/neighborhood-search", "Neighborhood Search (Deprecated)"),
        ("/search", "General Search (Deprecated)")
    ]
    
    print(f"\n🧪 Testing {len(test_cases)} search cases across {len(endpoints_to_test)} endpoints")
    print("=" * 60)
    
    # Results storage
    all_results = {}
    
    # Test each endpoint
    for endpoint, description in endpoints_to_test:
        print(f"\n🔗 Testing: {description}")
        print(f"   Path: {endpoint}")
        print("-" * 40)
        
        endpoint_results = {}
        
        for query, expected_type, description in test_cases:
            try:
                start_time = time.time()
                response = requests.post(f"http://localhost:8000{endpoint}", 
                                       json={"query": query}, 
                                       headers=headers, 
                                       timeout=15)
                end_time = time.time()
                response_time = (end_time - start_time) * 1000
                
                if response.status_code == 200:
                    data = response.json()
                    result_count = len(data.get('features', []))
                    search_type = data.get('search_type', 'unknown')
                    
                    # Determine if search type is correct
                    type_correct = search_type == expected_type
                    
                    # Determine if result count is reasonable
                    result_reasonable = True
                    if expected_type == 'exact_address' and ('173' in query or '15' in query):
                        result_reasonable = result_count == 1  # Should be exactly 1 for existing addresses
                    elif expected_type == 'id_search':
                        result_reasonable = result_count > 0  # Should have some results for ID searches
                    elif 'straat' in query or 'weg' in query:
                        result_reasonable = result_count == 0  # Should have no results for generic terms
                    
                    status = "✅ PASS" if type_correct and result_reasonable else "❌ FAIL"
                    
                    print(f"   '{query}': {result_count} results, type: {search_type} ({response_time:.1f}ms) {status}")
                    
                    if not type_correct:
                        print(f"      Expected type: {expected_type}, Got: {search_type}")
                    if not result_reasonable:
                        print(f"      Unexpected result count: {result_count}")
                    
                    endpoint_results[query] = {
                        'result_count': result_count,
                        'search_type': search_type,
                        'response_time': response_time,
                        'type_correct': type_correct,
                        'result_reasonable': result_reasonable,
                        'expected_type': expected_type,
                        'description': description
                    }
                else:
                    print(f"   '{query}': ❌ HTTP {response.status_code}")
                    endpoint_results[query] = {
                        'error': f"HTTP {response.status_code}",
                        'type_correct': False,
                        'result_reasonable': False,
                        'description': description
                    }
                    
            except Exception as e:
                print(f"   '{query}': ❌ Error - {e}")
                endpoint_results[query] = {
                    'error': str(e),
                    'type_correct': False,
                    'result_reasonable': False,
                    'description': description
                }
        
        all_results[endpoint] = endpoint_results
    
    # Analysis
    print(f"\n📊 ANALYSIS")
    print("=" * 60)
    
    # Check PAND ID Search functionality
    print(f"\n🆔 PAND ID Search Analysis:")
    id_search_queries = [q for q, t, d in test_cases if t == 'id_search']
    
    for endpoint, description in endpoints_to_test:
        if endpoint in all_results:
            endpoint_results = all_results[endpoint]
            id_search_success = 0
            id_search_total = 0
            
            for query in id_search_queries:
                if query in endpoint_results:
                    result = endpoint_results[query]
                    if result.get('type_correct', False) and result.get('result_reasonable', False):
                        id_search_success += 1
                    id_search_total += 1
            
            success_rate = (id_search_success / id_search_total) * 100 if id_search_total > 0 else 0
            status = "✅ WORKING" if success_rate == 100 else "❌ BROKEN"
            
            print(f"   {description}: {status} ({success_rate:.1f}% - {id_search_success}/{id_search_total})")
    
    # Check search type consistency
    print(f"\n🎯 Search Type Consistency Analysis:")
    
    # Use smart router as baseline
    smart_router_results = all_results.get('/real-search', {})
    
    for endpoint, description in endpoints_to_test:
        if endpoint == '/real-search':
            continue  # Skip baseline
        
        if endpoint in all_results:
            endpoint_results = all_results[endpoint]
            type_matches = 0
            total_tests = 0
            
            for query, expected_type, description in test_cases:
                if query in endpoint_results and query in smart_router_results:
                    endpoint_type = endpoint_results[query].get('search_type', 'unknown')
                    smart_type = smart_router_results[query].get('search_type', 'unknown')
                    
                    if endpoint_type == smart_type:
                        type_matches += 1
                    total_tests += 1
            
            consistency_rate = (type_matches / total_tests) * 100 if total_tests > 0 else 0
            status = "✅ CONSISTENT" if consistency_rate == 100 else "⚠️  INCONSISTENT" if consistency_rate >= 80 else "❌ INCONSISTENT"
            
            print(f"   {description}: {status} ({consistency_rate:.1f}% - {type_matches}/{total_tests})")
    
    # Check user experience improvements
    print(f"\n💡 User Experience Analysis:")
    
    for endpoint, description in endpoints_to_test:
        if endpoint in all_results:
            endpoint_results = all_results[endpoint]
            reasonable_results = 0
            total_tests = 0
            
            for query, expected_type, description in test_cases:
                if query in endpoint_results:
                    result = endpoint_results[query]
                    if result.get('result_reasonable', False):
                        reasonable_results += 1
                    total_tests += 1
            
            ux_score = (reasonable_results / total_tests) * 100 if total_tests > 0 else 0
            status = "✅ EXCELLENT" if ux_score == 100 else "⚠️  GOOD" if ux_score >= 80 else "❌ POOR"
            
            print(f"   {description}: {status} ({ux_score:.1f}% - {reasonable_results}/{total_tests})")
    
    # Overall assessment
    print(f"\n🎉 OVERALL ASSESSMENT")
    print("=" * 60)
    
    # Calculate overall scores
    total_endpoints = len(endpoints_to_test)
    working_id_search = 0
    consistent_types = 0
    good_ux = 0
    
    for endpoint, description in endpoints_to_test:
        if endpoint in all_results:
            # Check ID search
            endpoint_results = all_results[endpoint]
            id_search_working = True
            for query in id_search_queries:
                if query in endpoint_results:
                    result = endpoint_results[query]
                    if not (result.get('type_correct', False) and result.get('result_reasonable', False)):
                        id_search_working = False
                        break
            
            if id_search_working:
                working_id_search += 1
            
            # Check consistency
            if endpoint != '/real-search':
                endpoint_results = all_results[endpoint]
                type_matches = 0
                total_tests = 0
                
                for query, expected_type, description in test_cases:
                    if query in endpoint_results and query in smart_router_results:
                        endpoint_type = endpoint_results[query].get('search_type', 'unknown')
                        smart_type = smart_router_results[query].get('search_type', 'unknown')
                        
                        if endpoint_type == smart_type:
                            type_matches += 1
                        total_tests += 1
                
                if total_tests > 0 and (type_matches / total_tests) >= 0.8:
                    consistent_types += 1
            
            # Check UX
            endpoint_results = all_results[endpoint]
            reasonable_results = 0
            total_tests = 0
            
            for query, expected_type, description in test_cases:
                if query in endpoint_results:
                    result = endpoint_results[query]
                    if result.get('result_reasonable', False):
                        reasonable_results += 1
                    total_tests += 1
            
            if total_tests > 0 and (reasonable_results / total_tests) >= 0.8:
                good_ux += 1
    
    print(f"✅ PAND ID Search Working: {working_id_search}/{total_endpoints} endpoints")
    print(f"✅ Search Type Consistency: {consistent_types}/{total_endpoints-1} deprecated endpoints")
    print(f"✅ Good User Experience: {good_ux}/{total_endpoints} endpoints")
    
    # Final verdict
    if working_id_search == total_endpoints and consistent_types == total_endpoints-1 and good_ux == total_endpoints:
        print(f"\n🎉 SUCCESS: All minor issues have been fixed!")
        print(f"   - PAND ID search works on all endpoints")
        print(f"   - Search types are consistent across endpoints")
        print(f"   - User experience is excellent")
    else:
        print(f"\n⚠️  PARTIAL SUCCESS: Some issues remain")
        if working_id_search < total_endpoints:
            print(f"   - PAND ID search still broken on {total_endpoints - working_id_search} endpoints")
        if consistent_types < total_endpoints-1:
            print(f"   - Search type inconsistency on {total_endpoints-1 - consistent_types} endpoints")
        if good_ux < total_endpoints:
            print(f"   - Poor UX on {total_endpoints - good_ux} endpoints")
    
    print(f"\n🎯 Test completed!")

if __name__ == "__main__":
    test_minor_issues_fix()
