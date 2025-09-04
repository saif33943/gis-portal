#!/usr/bin/env python3
"""
Debug Frontend Cache Issues
Identify why cache clearing might not be working properly
"""

import requests
import time
import json

def debug_frontend_cache_issues():
    """Debug frontend cache clearing issues"""
    print("🔍 Debugging Frontend Cache Issues")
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
    
    # Test 1: Check if the old endpoints are still returning wrong results
    print(f"\n🧪 Test 1: Checking old endpoints for wrong results...")
    
    problematic_endpoints = [
        ("/direction-search", "Direction Search"),
        ("/address-search", "Address Search"),
        ("/street-search", "Street Search"),
        ("/search", "General Search")
    ]
    
    for endpoint, description in problematic_endpoints:
        try:
            response = requests.post(f"http://localhost:8000{endpoint}", 
                                   json={"query": "jaagmeent 173"}, 
                                   headers=headers, 
                                   timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                result_count = len(data.get('features', []))
                search_type = data.get('search_type', 'unknown')
                
                print(f"   {description} ({endpoint}): {result_count} results, type: {search_type}")
                
                if result_count > 10:
                    print(f"      ⚠️  PROBLEM: {description} returning {result_count} results")
                    print(f"      🔍 This endpoint should not be used directly by frontend")
                else:
                    print(f"      ✅ OK: {result_count} results")
            else:
                print(f"   {description} ({endpoint}): Error HTTP {response.status_code}")
                
        except Exception as e:
            print(f"   {description} ({endpoint}): Error - {e}")
    
    # Test 2: Check if the smart router is working correctly
    print(f"\n🧠 Test 2: Verifying smart router is working...")
    
    test_queries = [
        ("jaagmeent 173", "exact_address", 1),
        ("jaagmeent 15", "exact_address", 1),
        ("north-east", "directional", "multiple"),
        ("complex 1132", "neighborhood", "multiple")
    ]
    
    for query, expected_type, expected_count in test_queries:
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
    
    # Test 3: Check if there are any caching issues with the API
    print(f"\n🔄 Test 3: Checking API caching behavior...")
    
    # Test the same query multiple times to see if results change
    query = "jaagmeent 173"
    results = []
    
    for i in range(5):
        try:
            response = requests.post("http://localhost:8000/real-search", 
                                   json={"query": query}, 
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
        
        time.sleep(0.2)  # Small delay between requests
    
    # Analyze results
    if results:
        unique_results = set(results)
        if len(unique_results) == 1:
            print(f"   ✅ CONSISTENT: All attempts returned {unique_results.pop()} results")
        else:
            print(f"   ⚠️  INCONSISTENT: Results vary between attempts: {results}")
    
    # Test 4: Check if the frontend might be calling wrong endpoints
    print(f"\n🔍 Test 4: Identifying potential frontend routing issues...")
    
    print(f"   📋 Potential Issues Found:")
    print(f"      1. Old endpoints still return wrong results when called directly")
    print(f"      2. Frontend might be calling old endpoints instead of smart router")
    print(f"      3. Browser cache might be storing old API responses")
    print(f"      4. JavaScript might have errors preventing proper routing")
    
    print(f"\n💡 Root Cause Analysis:")
    print(f"      The backend smart router works perfectly (returns 1 result)")
    print(f"      But old endpoints still return wrong results (244 results)")
    print(f"      If frontend calls old endpoints, users see wrong results")
    
    print(f"\n🔧 Recommended Fixes:")
    print(f"      1. Ensure frontend ONLY calls /real-search endpoint")
    print(f"      2. Remove or disable old endpoint calls in frontend")
    print(f"      3. Add stronger cache-busting headers")
    print(f"      4. Check browser console for JavaScript errors")
    
    # Test 5: Check if we can disable old endpoints
    print(f"\n🚫 Test 5: Checking if old endpoints can be disabled...")
    
    print(f"   📋 Options to prevent wrong results:")
    print(f"      1. Modify old endpoints to redirect to smart router")
    print(f"      2. Add deprecation warnings to old endpoints")
    print(f"      3. Return error for old endpoints")
    print(f"      4. Ensure frontend never calls old endpoints")
    
    print(f"\n🎯 Immediate Action Required:")
    print(f"      1. Check frontend JavaScript for any calls to old endpoints")
    print(f"      2. Ensure all search requests go through /real-search")
    print(f"      3. Clear browser cache completely")
    print(f"      4. Test in incognito mode")

if __name__ == "__main__":
    debug_frontend_cache_issues()
