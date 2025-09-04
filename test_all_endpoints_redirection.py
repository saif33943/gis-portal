#!/usr/bin/env python3
"""
Test All Endpoints Redirection
Check if all endpoints are correctly redirecting to smart search router
"""

import requests
import json
import time

def test_all_endpoints_redirection():
    """Test all endpoints to verify they redirect to smart search router"""
    print("🔍 Testing All Endpoints Redirection to Smart Search Router")
    print("=" * 70)
    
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
    
    # Test queries that should return different results
    test_queries = [
        ("jaagmeent 173", "exact_address", 1, "Should return exactly 1 result"),
        ("jaagmeent 15", "exact_address", 1, "Should return exactly 1 result"),
        ("north-east", "directional", "multiple", "Should return multiple results"),
        ("complex 1132", "neighborhood", "multiple", "Should return multiple results"),
        ("jaagmeent", "street_name", "multiple", "Should return multiple results"),
        ("1312 AB", "postal_code", "multiple", "Should return multiple results")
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
    
    print(f"\n🧪 Testing {len(endpoints_to_test)} endpoints with {len(test_queries)} queries each")
    print("=" * 70)
    
    # Results storage
    all_results = {}
    
    # Test each endpoint
    for endpoint, description in endpoints_to_test:
        print(f"\n📋 Testing: {description}")
        print(f"   Endpoint: {endpoint}")
        print("-" * 50)
        
        endpoint_results = {}
        
        for query, expected_type, expected_count, description in test_queries:
            try:
                start_time = time.time()
                response = requests.post(f"http://localhost:8000{endpoint}", 
                                       json={"query": query}, 
                                       headers=headers, 
                                       timeout=10)
                end_time = time.time()
                response_time = (end_time - start_time) * 1000
                
                if response.status_code == 200:
                    data = response.json()
                    result_count = len(data.get('features', []))
                    search_type = data.get('search_type', 'unknown')
                    
                    # Determine if result is correct
                    result_correct = False
                    if expected_count == 1:
                        result_correct = result_count == 1
                    elif expected_count == "multiple":
                        result_correct = result_count > 1
                    
                    # Determine if search type is correct
                    type_correct = search_type == expected_type
                    
                    status = "✅ PASS" if result_correct and type_correct else "❌ FAIL"
                    
                    print(f"   '{query}': {result_count} results, type: {search_type} ({response_time:.1f}ms) {status}")
                    
                    if not result_correct or not type_correct:
                        print(f"      Expected: {expected_count} results, type: {expected_type}")
                        print(f"      Got: {result_count} results, type: {search_type}")
                    
                    endpoint_results[query] = {
                        'result_count': result_count,
                        'search_type': search_type,
                        'response_time': response_time,
                        'correct': result_correct and type_correct,
                        'expected_count': expected_count,
                        'expected_type': expected_type
                    }
                else:
                    print(f"   '{query}': ❌ HTTP {response.status_code}")
                    endpoint_results[query] = {
                        'error': f"HTTP {response.status_code}",
                        'correct': False
                    }
                    
            except Exception as e:
                print(f"   '{query}': ❌ Error - {e}")
                endpoint_results[query] = {
                    'error': str(e),
                    'correct': False
                }
        
        all_results[endpoint] = endpoint_results
    
    # Summary analysis
    print(f"\n📊 SUMMARY ANALYSIS")
    print("=" * 70)
    
    # Check if all endpoints return consistent results
    print(f"\n🎯 Consistency Check:")
    
    # Get the smart router results as baseline
    smart_router_results = all_results.get('/real-search', {})
    
    for endpoint, description in endpoints_to_test:
        if endpoint == '/real-search':
            continue  # Skip the baseline
        
        endpoint_results = all_results.get(endpoint, {})
        consistent_count = 0
        total_tests = len(test_queries)
        
        for query, _, _, _ in test_queries:
            smart_result = smart_router_results.get(query, {})
            endpoint_result = endpoint_results.get(query, {})
            
            if (smart_result.get('result_count') == endpoint_result.get('result_count') and
                smart_result.get('search_type') == endpoint_result.get('search_type')):
                consistent_count += 1
        
        consistency_percentage = (consistent_count / total_tests) * 100
        status = "✅ CONSISTENT" if consistency_percentage == 100 else f"❌ INCONSISTENT ({consistency_percentage:.1f}%)"
        
        print(f"   {description}: {status}")
        print(f"      {consistent_count}/{total_tests} tests match smart router")
    
    # Performance analysis
    print(f"\n⏱️  Performance Analysis:")
    
    for endpoint, description in endpoints_to_test:
        endpoint_results = all_results.get(endpoint, {})
        response_times = [r.get('response_time', 0) for r in endpoint_results.values() if 'response_time' in r]
        
        if response_times:
            avg_time = sum(response_times) / len(response_times)
            max_time = max(response_times)
            min_time = min(response_times)
            
            performance_status = "✅ FAST" if avg_time < 100 else "⚠️  MODERATE" if avg_time < 500 else "❌ SLOW"
            
            print(f"   {description}: {performance_status}")
            print(f"      Avg: {avg_time:.1f}ms, Min: {min_time:.1f}ms, Max: {max_time:.1f}ms")
    
    # Success rate analysis
    print(f"\n📈 Success Rate Analysis:")
    
    for endpoint, description in endpoints_to_test:
        endpoint_results = all_results.get(endpoint, {})
        successful_tests = sum(1 for r in endpoint_results.values() if r.get('correct', False))
        total_tests = len(test_queries)
        success_rate = (successful_tests / total_tests) * 100
        
        status = "✅ EXCELLENT" if success_rate == 100 else "⚠️  GOOD" if success_rate >= 80 else "❌ POOR"
        
        print(f"   {description}: {status}")
        print(f"      {successful_tests}/{total_tests} tests passed ({success_rate:.1f}%)")
    
    # Final recommendations
    print(f"\n💡 Final Recommendations:")
    
    # Check if all deprecated endpoints are working correctly
    deprecated_endpoints = [ep for ep, desc in endpoints_to_test if ep != '/real-search']
    all_deprecated_working = all(
        all_results.get(ep, {}).get(query, {}).get('correct', False)
        for ep in deprecated_endpoints
        for query, _, _, _ in test_queries
    )
    
    if all_deprecated_working:
        print("   ✅ All deprecated endpoints are correctly redirecting to smart router")
        print("   ✅ Users will get consistent results regardless of which endpoint is called")
        print("   ✅ Frontend cache issues should be resolved")
    else:
        print("   ❌ Some deprecated endpoints are not working correctly")
        print("   ❌ Users may still see inconsistent results")
        print("   ❌ Further investigation needed")
    
    print(f"\n🎉 Test completed!")

if __name__ == "__main__":
    test_all_endpoints_redirection()
