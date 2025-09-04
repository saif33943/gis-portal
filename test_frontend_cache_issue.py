#!/usr/bin/env python3
"""
Test Frontend Cache Issue
Check if there's a caching issue causing the user to see old results
"""

import requests
import json
import time

def test_frontend_cache_issue():
    """Test if there's a frontend caching issue"""
    print("🔍 Testing Frontend Cache Issue")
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
    
    # Test the specific query multiple times to check for caching
    query = "jaagmeent 173"
    print(f"\n🧪 Testing '{query}' multiple times to check for caching...")
    
    results = []
    
    for i in range(5):
        print(f"\n[{i+1}/5] Testing '{query}'...")
        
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
                
                results.append({
                    'attempt': i+1,
                    'search_type': search_type,
                    'result_count': result_count,
                    'timestamp': time.time()
                })
                
                if result_count > 10:
                    print(f"   ⚠️  WARNING: High result count ({result_count})")
                else:
                    print(f"   ✅ Normal result count ({result_count})")
                
            else:
                print(f"   ❌ Error: HTTP {response.status_code}")
                
        except Exception as e:
            print(f"   ❌ Error: {e}")
        
        # Small delay between requests
        time.sleep(0.5)
    
    # Analyze results
    print(f"\n📊 Analysis of {len(results)} attempts:")
    print("-" * 60)
    
    if results:
        result_counts = [r['result_count'] for r in results]
        search_types = [r['search_type'] for r in results]
        
        print(f"   📈 Result counts: {result_counts}")
        print(f"   🎯 Search types: {search_types}")
        
        # Check for consistency
        unique_counts = set(result_counts)
        unique_types = set(search_types)
        
        if len(unique_counts) == 1 and len(unique_types) == 1:
            print(f"   ✅ CONSISTENT: All attempts returned the same result")
            print(f"   📊 Final result: {unique_counts.pop()} results, type: {unique_types.pop()}")
        else:
            print(f"   ⚠️  INCONSISTENT: Results vary between attempts")
            print(f"   📊 Count variations: {unique_counts}")
            print(f"   🎯 Type variations: {unique_types}")
        
        # Check if any attempt returned 244 results
        if 244 in result_counts:
            print(f"   ❌ PROBLEM: Found 244 results in attempt(s): {[i+1 for i, r in enumerate(results) if r['result_count'] == 244]}")
        else:
            print(f"   ✅ GOOD: No 244 results found in any attempt")
    
    # Test different endpoints to see if they're being used
    print(f"\n🔍 Testing different endpoints for '{query}'...")
    
    endpoints = [
        ("/real-search", "Smart Search Router"),
        ("/search", "General Search"),
        ("/address-search", "Address Search"),
        ("/street-search", "Street Search"),
    ]
    
    for endpoint, description in endpoints:
        print(f"\n   Testing {description} ({endpoint})...")
        
        try:
            response = requests.post(f"http://localhost:8000{endpoint}", 
                                   json={"query": query}, 
                                   headers=headers, 
                                   timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                result_count = len(data.get('features', []))
                search_type = data.get('search_type', 'unknown')
                
                print(f"      📊 Results: {result_count}")
                print(f"      🎯 Type: {search_type}")
                
                if result_count > 10:
                    print(f"      ⚠️  WARNING: High result count!")
                else:
                    print(f"      ✅ Normal result count")
                
            else:
                print(f"      ❌ Error: HTTP {response.status_code}")
                
        except Exception as e:
            print(f"      ❌ Error: {e}")

if __name__ == "__main__":
    test_frontend_cache_issue()
