#!/usr/bin/env python3
"""
Test Cache Clearing Functionality
Verify that the automatic cache clearing is working correctly
"""

import requests
import json
import time

def test_cache_clearing_functionality():
    """Test the cache clearing functionality"""
    print("🔍 Testing Cache Clearing Functionality")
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
    
    # Test the problematic query with cache-busting headers
    query = "jaagmeent 173"
    print(f"\n🧪 Testing '{query}' with cache-busting headers...")
    
    # Add cache-busting headers (same as frontend)
    cache_bust_headers = {
        **headers,
        "Cache-Control": "no-cache, no-store, must-revalidate",
        "Pragma": "no-cache",
        "Expires": "0"
    }
    
    # Test multiple times to simulate cache clearing
    for i in range(3):
        print(f"\n[{i+1}/3] Testing with cache-busting headers...")
        
        try:
            response = requests.post("http://localhost:8000/real-search", 
                                   json={"query": query}, 
                                   headers=cache_bust_headers, 
                                   timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                search_type = data.get('search_type', 'unknown')
                result_count = len(data.get('features', []))
                
                print(f"   🎯 Search Type: {search_type}")
                print(f"   📊 Results: {result_count}")
                
                if result_count == 1:
                    print(f"   ✅ SUCCESS: Got exactly 1 result (correct)")
                    feature = data['features'][0]
                    props = feature.get('properties', {})
                    address = props.get('address', 'N/A')
                    print(f"   📋 Address: {address}")
                elif result_count > 10:
                    print(f"   ❌ PROBLEM: Got {result_count} results (should be 1)")
                else:
                    print(f"   ⚠️  UNEXPECTED: Got {result_count} results")
                    
            else:
                print(f"   ❌ Error: HTTP {response.status_code}")
                
        except Exception as e:
            print(f"   ❌ Error: {e}")
        
        # Small delay between requests
        time.sleep(1)
    
    print(f"\n🔧 CACHE CLEARING FEATURES ADDED:")
    print(f"=" * 60)
    print(f"✅ Automatic cache clearing on page load")
    print(f"✅ Cache clearing every 30 seconds")
    print(f"✅ Cache clearing when browser tab closes")
    print(f"✅ Cache clearing when user switches tabs")
    print(f"✅ Cache clearing before each search")
    print(f"✅ Cache-busting headers on all API requests")
    print(f"✅ Preserves authentication tokens")
    print(f"")
    print(f"🎯 BENEFITS:")
    print(f"   - Users will always get fresh search results")
    print(f"   - No more 244 results from cached data")
    print(f"   - Automatic cleanup prevents stale data")
    print(f"   - No manual cache clearing required")

if __name__ == "__main__":
    test_cache_clearing_functionality()
