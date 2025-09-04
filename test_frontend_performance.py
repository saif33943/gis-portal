#!/usr/bin/env python3
"""
Frontend Performance Test
Test various frontend performance issues and identify problems
"""

import requests
import time
import json

def test_frontend_performance():
    """Test frontend performance issues"""
    print("🔍 Testing Frontend Performance Issues")
    print("=" * 60)
    
    # Login to get token
    print("🔐 Logging in...")
    login_response = requests.post("http://localhost:8000/login", 
                                 json={"username": "admin", "password": "admin123"})
    
    if login_response.status_code != 200:
        print("❌ Failed to login")
        return
    
    token = login_response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    print("✅ Login successful")
    
    # Test 1: Check if the problematic search is still returning 244 results
    print(f"\n🧪 Test 1: Checking 'jaagmeent 173' search...")
    query = "jaagmeent 173"
    
    try:
        response = requests.post("http://localhost:8000/real-search", 
                               json={"query": query}, 
                               headers=headers, 
                               timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            search_type = data.get('search_type', 'unknown')
            result_count = len(data.get('features', []))
            
            print(f"   🎯 Search Type: {search_type}")
            print(f"   📊 Results: {result_count}")
            
            if result_count == 1:
                print(f"   ✅ SUCCESS: Got exactly 1 result (correct)")
            elif result_count > 10:
                print(f"   ❌ PROBLEM: Got {result_count} results (should be 1)")
                print(f"   🔍 This indicates the frontend might still be using old cached data")
            else:
                print(f"   ⚠️  UNEXPECTED: Got {result_count} results")
                
        else:
            print(f"   ❌ Error: HTTP {response.status_code}")
            
    except Exception as e:
        print(f"   ❌ Error: {e}")
    
    # Test 2: Check response times
    print(f"\n⏱️  Test 2: Checking response times...")
    queries = ["jaagmeent 173", "jaagmeent 15", "complex 1132", "north-east"]
    
    for query in queries:
        start_time = time.time()
        try:
            response = requests.post("http://localhost:8000/real-search", 
                                   json={"query": query}, 
                                   headers=headers, 
                                   timeout=10)
            
            end_time = time.time()
            response_time = (end_time - start_time) * 1000  # Convert to milliseconds
            
            if response.status_code == 200:
                data = response.json()
                result_count = len(data.get('features', []))
                print(f"   '{query}': {response_time:.1f}ms, {result_count} results")
                
                if response_time > 2000:  # More than 2 seconds
                    print(f"      ⚠️  SLOW: Response time is {response_time:.1f}ms")
                elif response_time > 1000:  # More than 1 second
                    print(f"      ⚠️  MODERATE: Response time is {response_time:.1f}ms")
                else:
                    print(f"      ✅ FAST: Response time is {response_time:.1f}ms")
            else:
                print(f"   '{query}': Error HTTP {response.status_code}")
                
        except Exception as e:
            print(f"   '{query}': Error - {e}")
    
    # Test 3: Check if different endpoints are being used
    print(f"\n🔍 Test 3: Checking which endpoints are being called...")
    endpoints_to_test = [
        ("/real-search", "Smart Search Router"),
        ("/search", "General Search"),
        ("/address-search", "Address Search"),
        ("/street-search", "Street Search"),
        ("/direction-search", "Direction Search"),
        ("/neighborhood-search", "Neighborhood Search")
    ]
    
    for endpoint, description in endpoints_to_test:
        try:
            start_time = time.time()
            response = requests.post(f"http://localhost:8000{endpoint}", 
                                   json={"query": "jaagmeent 173"}, 
                                   headers=headers, 
                                   timeout=10)
            
            end_time = time.time()
            response_time = (end_time - start_time) * 1000
            
            if response.status_code == 200:
                data = response.json()
                result_count = len(data.get('features', []))
                search_type = data.get('search_type', 'unknown')
                
                print(f"   {description} ({endpoint}): {response_time:.1f}ms, {result_count} results, type: {search_type}")
                
                # Check if this endpoint is returning the wrong number of results
                if endpoint != "/real-search" and result_count > 10:
                    print(f"      ⚠️  WARNING: {description} returning {result_count} results (should use smart router)")
            else:
                print(f"   {description} ({endpoint}): Error HTTP {response.status_code}")
                
        except Exception as e:
            print(f"   {description} ({endpoint}): Error - {e}")
    
    # Test 4: Check frontend cache clearing
    print(f"\n🧹 Test 4: Testing cache clearing effectiveness...")
    
    # Test multiple times to see if cache clearing is working
    results = []
    for i in range(3):
        try:
            response = requests.post("http://localhost:8000/real-search", 
                                   json={"query": "jaagmeent 173"}, 
                                   headers=headers, 
                                   timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                result_count = len(data.get('features', []))
                results.append(result_count)
                print(f"   Attempt {i+1}: {result_count} results")
            else:
                print(f"   Attempt {i+1}: Error HTTP {response.status_code}")
                
        except Exception as e:
            print(f"   Attempt {i+1}: Error - {e}")
        
        time.sleep(0.5)  # Small delay between requests
    
    # Analyze results
    if results:
        unique_results = set(results)
        if len(unique_results) == 1:
            print(f"   ✅ CONSISTENT: All attempts returned {unique_results.pop()} results")
        else:
            print(f"   ⚠️  INCONSISTENT: Results vary between attempts: {results}")
    
    # Test 5: Check for potential frontend issues
    print(f"\n🔧 Test 5: Identifying potential frontend issues...")
    
    # Check if the frontend is making the right API calls
    print(f"   📋 Potential Issues:")
    print(f"      1. Browser cache not cleared properly")
    print(f"      2. Frontend still calling old endpoints")
    print(f"      3. JavaScript errors preventing proper functionality")
    print(f"      4. Network issues or timeouts")
    print(f"      5. Authentication token issues")
    
    print(f"\n💡 Recommendations:")
    print(f"      1. Clear browser cache completely (Ctrl+Shift+Delete)")
    print(f"      2. Hard refresh the page (Ctrl+F5)")
    print(f"      3. Check browser console for JavaScript errors")
    print(f"      4. Try incognito/private browsing mode")
    print(f"      5. Check if the frontend is using the correct API endpoint")
    
    # Test 6: Verify the smart search router is working
    print(f"\n🧠 Test 6: Verifying smart search router...")
    
    test_cases = [
        ("jaagmeent 173", "exact_address", 1),
        ("jaagmeent", "street_name", "multiple"),
        ("north-east", "directional", "multiple"),
        ("complex 1132", "neighborhood", "multiple"),
        ("1312 AB", "postal_code", "multiple")
    ]
    
    for query, expected_type, expected_count in test_cases:
        try:
            response = requests.post("http://localhost:8000/real-search", 
                                   json={"query": query}, 
                                   headers=headers, 
                                   timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                actual_type = data.get('search_type', 'unknown')
                actual_count = len(data.get('features', []))
                
                type_correct = actual_type == expected_type
                count_reasonable = True
                
                if expected_count == 1:
                    count_reasonable = actual_count == 1
                elif expected_count == "multiple":
                    count_reasonable = actual_count > 1
                
                if type_correct and count_reasonable:
                    print(f"   ✅ '{query}': {actual_type} ({actual_count} results)")
                else:
                    print(f"   ❌ '{query}': Expected {expected_type}, got {actual_type} ({actual_count} results)")
            else:
                print(f"   ❌ '{query}': Error HTTP {response.status_code}")
                
        except Exception as e:
            print(f"   ❌ '{query}': Error - {e}")

if __name__ == "__main__":
    test_frontend_performance()
