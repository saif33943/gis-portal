#!/usr/bin/env python3
"""
Comprehensive Search Testing
Test all search types: straatnaam, address, directional, pand ID, and complex searches
"""

import requests
import json
import time

def comprehensive_search_testing():
    """Comprehensive testing of all search types across all endpoints"""
    print("🔍 Comprehensive Search Testing")
    print("=" * 80)
    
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
    
    # Comprehensive test queries organized by search type
    test_categories = {
        "Straatnaam Search (Street Name)": [
            ("jaagmeent", "street_name", "multiple", "Street name only"),
            ("schapenmeent", "street_name", "multiple", "Another street name"),
            ("rietmeent", "street_name", "multiple", "Third street name"),
            ("wilgengriend", "street_name", "multiple", "Fourth street name"),
            ("straat", "street_name", "multiple", "Generic street term"),
            ("weg", "street_name", "multiple", "Generic road term")
        ],
        
        "Address Search (Exact Address)": [
            ("jaagmeent 173", "exact_address", 1, "Exact address with number"),
            ("jaagmeent 15", "exact_address", 1, "Another exact address"),
            ("schapenmeent 25", "exact_address", 1, "Third exact address"),
            ("rietmeent 10", "exact_address", 1, "Fourth exact address"),
            ("wilgengriend 5", "exact_address", 1, "Fifth exact address"),
            ("jaagmeent 177", "exact_address", 1, "Sixth exact address")
        ],
        
        "Directional Search": [
            ("north-east", "directional", "multiple", "Cardinal direction"),
            ("north", "directional", "multiple", "Single direction"),
            ("south", "directional", "multiple", "Another direction"),
            ("east", "directional", "multiple", "Third direction"),
            ("west", "directional", "multiple", "Fourth direction"),
            ("northeast", "directional", "multiple", "Combined direction")
        ],
        
        "PAND ID Search": [
            ("12345", "id_search", "multiple", "Numeric PAND ID"),
            ("67890", "id_search", "multiple", "Another PAND ID"),
            ("11111", "id_search", "multiple", "Third PAND ID"),
            ("22222", "id_search", "multiple", "Fourth PAND ID"),
            ("33333", "id_search", "multiple", "Fifth PAND ID"),
            ("44444", "id_search", "multiple", "Sixth PAND ID")
        ],
        
        "Complex Search": [
            ("complex 1132", "neighborhood", "multiple", "Complex name"),
            ("bouwblok a", "neighborhood", "multiple", "Building block"),
            ("wijk 1", "neighborhood", "multiple", "Neighborhood"),
            ("buurt centrum", "neighborhood", "multiple", "District"),
            ("complex 1000", "neighborhood", "multiple", "Another complex"),
            ("bouwblok b", "neighborhood", "multiple", "Another building block")
        ]
    }
    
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
    
    print(f"\n🧪 Testing {len(endpoints_to_test)} endpoints across {len(test_categories)} search categories")
    print("=" * 80)
    
    # Results storage
    all_results = {}
    
    # Test each search category
    for category_name, test_queries in test_categories.items():
        print(f"\n📋 Testing Category: {category_name}")
        print("=" * 60)
        
        category_results = {}
        
        # Test each endpoint for this category
        for endpoint, description in endpoints_to_test:
            print(f"\n   🔗 Endpoint: {description}")
            print(f"      Path: {endpoint}")
            print("-" * 40)
            
            endpoint_results = {}
            
            for query, expected_type, expected_count, description in test_queries:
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
                        
                        # Determine if result is correct
                        result_correct = False
                        if expected_count == 1:
                            result_correct = result_count == 1
                        elif expected_count == "multiple":
                            result_correct = result_count > 0  # At least some results
                        
                        # Determine if search type is correct
                        type_correct = search_type == expected_type
                        
                        status = "✅ PASS" if result_correct and type_correct else "❌ FAIL"
                        
                        print(f"      '{query}': {result_count} results, type: {search_type} ({response_time:.1f}ms) {status}")
                        
                        if not result_correct or not type_correct:
                            print(f"         Expected: {expected_count} results, type: {expected_type}")
                            print(f"         Got: {result_count} results, type: {search_type}")
                        
                        endpoint_results[query] = {
                            'result_count': result_count,
                            'search_type': search_type,
                            'response_time': response_time,
                            'correct': result_correct and type_correct,
                            'expected_count': expected_count,
                            'expected_type': expected_type,
                            'description': description
                        }
                    else:
                        print(f"      '{query}': ❌ HTTP {response.status_code}")
                        endpoint_results[query] = {
                            'error': f"HTTP {response.status_code}",
                            'correct': False,
                            'description': description
                        }
                        
                except Exception as e:
                    print(f"      '{query}': ❌ Error - {e}")
                    endpoint_results[query] = {
                        'error': str(e),
                        'correct': False,
                        'description': description
                    }
            
            category_results[endpoint] = endpoint_results
        
        all_results[category_name] = category_results
    
    # Comprehensive analysis
    print(f"\n📊 COMPREHENSIVE ANALYSIS")
    print("=" * 80)
    
    # Category-wise analysis
    print(f"\n🎯 Category-wise Analysis:")
    
    for category_name, category_results in all_results.items():
        print(f"\n   📋 {category_name}:")
        
        # Calculate success rates for each endpoint in this category
        for endpoint, description in endpoints_to_test:
            if endpoint in category_results:
                endpoint_results = category_results[endpoint]
                successful_tests = sum(1 for r in endpoint_results.values() if r.get('correct', False))
                total_tests = len(endpoint_results)
                success_rate = (successful_tests / total_tests) * 100 if total_tests > 0 else 0
                
                status = "✅ EXCELLENT" if success_rate == 100 else "⚠️  GOOD" if success_rate >= 80 else "❌ POOR"
                
                print(f"      {description}: {status} ({success_rate:.1f}% - {successful_tests}/{total_tests})")
    
    # Endpoint-wise analysis
    print(f"\n🔗 Endpoint-wise Analysis:")
    
    for endpoint, description in endpoints_to_test:
        print(f"\n   📋 {description}:")
        
        total_successful = 0
        total_tests = 0
        
        for category_name, category_results in all_results.items():
            if endpoint in category_results:
                endpoint_results = category_results[endpoint]
                successful_tests = sum(1 for r in endpoint_results.values() if r.get('correct', False))
                total_tests_category = len(endpoint_results)
                
                total_successful += successful_tests
                total_tests += total_tests_category
                
                success_rate = (successful_tests / total_tests_category) * 100 if total_tests_category > 0 else 0
                print(f"      {category_name}: {success_rate:.1f}% ({successful_tests}/{total_tests_category})")
        
        overall_success_rate = (total_successful / total_tests) * 100 if total_tests > 0 else 0
        overall_status = "✅ EXCELLENT" if overall_success_rate == 100 else "⚠️  GOOD" if overall_success_rate >= 80 else "❌ POOR"
        
        print(f"      Overall: {overall_status} ({overall_success_rate:.1f}% - {total_successful}/{total_tests})")
    
    # Performance analysis
    print(f"\n⏱️  Performance Analysis:")
    
    for endpoint, description in endpoints_to_test:
        all_response_times = []
        
        for category_name, category_results in all_results.items():
            if endpoint in category_results:
                endpoint_results = category_results[endpoint]
                response_times = [r.get('response_time', 0) for r in endpoint_results.values() if 'response_time' in r]
                all_response_times.extend(response_times)
        
        if all_response_times:
            avg_time = sum(all_response_times) / len(all_response_times)
            max_time = max(all_response_times)
            min_time = min(all_response_times)
            
            performance_status = "✅ FAST" if avg_time < 100 else "⚠️  MODERATE" if avg_time < 500 else "❌ SLOW"
            
            print(f"   {description}: {performance_status}")
            print(f"      Avg: {avg_time:.1f}ms, Min: {min_time:.1f}ms, Max: {max_time:.1f}ms")
    
    # Search type accuracy analysis
    print(f"\n🎯 Search Type Accuracy Analysis:")
    
    for category_name, category_results in all_results.items():
        print(f"\n   📋 {category_name}:")
        
        # Get smart router results as baseline
        smart_router_results = category_results.get('/real-search', {})
        
        for endpoint, description in endpoints_to_test:
            if endpoint == '/real-search':
                continue  # Skip baseline
            
            if endpoint in category_results:
                endpoint_results = category_results[endpoint]
                type_matches = 0
                total_tests = len(endpoint_results)
                
                for query, expected_type, expected_count, description in test_categories[category_name]:
                    if query in endpoint_results and query in smart_router_results:
                        endpoint_type = endpoint_results[query].get('search_type', 'unknown')
                        smart_type = smart_router_results[query].get('search_type', 'unknown')
                        
                        if endpoint_type == smart_type:
                            type_matches += 1
                
                accuracy_rate = (type_matches / total_tests) * 100 if total_tests > 0 else 0
                status = "✅ ACCURATE" if accuracy_rate == 100 else "⚠️  PARTIAL" if accuracy_rate >= 80 else "❌ INACCURATE"
                
                print(f"      {description}: {status} ({accuracy_rate:.1f}% - {type_matches}/{total_tests})")
    
    # Final recommendations
    print(f"\n💡 Final Recommendations:")
    
    # Check overall consistency
    smart_router_results = {}
    for category_name, category_results in all_results.items():
        if '/real-search' in category_results:
            smart_router_results[category_name] = category_results['/real-search']
    
    all_consistent = True
    for category_name, category_results in all_results.items():
        for endpoint, description in endpoints_to_test:
            if endpoint != '/real-search' and endpoint in category_results:
                endpoint_results = category_results[endpoint]
                smart_results = smart_router_results.get(category_name, {})
                
                for query in endpoint_results:
                    if query in smart_results:
                        endpoint_type = endpoint_results[query].get('search_type', 'unknown')
                        smart_type = smart_results[query].get('search_type', 'unknown')
                        
                        if endpoint_type != smart_type:
                            all_consistent = False
                            break
    
    if all_consistent:
        print("   ✅ All endpoints are consistently redirecting to smart router")
        print("   ✅ Search type identification is accurate across all endpoints")
        print("   ✅ Users will experience consistent results")
    else:
        print("   ❌ Some endpoints still have inconsistencies")
        print("   ❌ Further investigation needed for search type accuracy")
    
    print(f"\n🎉 Comprehensive testing completed!")

if __name__ == "__main__":
    comprehensive_search_testing()
