#!/usr/bin/env python3
"""
Browser Cache Clear Test
Help clear browser cache and verify the fix is working
"""

import requests
import json

def test_browser_cache_clear():
    """Test to help clear browser cache"""
    print("🔍 Browser Cache Clear Test")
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
    
    # Add cache-busting headers
    cache_bust_headers = {
        **headers,
        "Cache-Control": "no-cache, no-store, must-revalidate",
        "Pragma": "no-cache",
        "Expires": "0"
    }
    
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
                print(f"   🔍 Analyzing results...")
                address_counts = {}
                for feature in data['features'][:10]:
                    props = feature.get('properties', {})
                    address = props.get('address', 'No Address')
                    address_counts[address] = address_counts.get(address, 0) + 1
                
                print(f"   📊 Address breakdown (top 5):")
                for address, count in sorted(address_counts.items(), key=lambda x: x[1], reverse=True)[:5]:
                    print(f"      {address}: {count}")
            else:
                print(f"   ⚠️  UNEXPECTED: Got {result_count} results")
                
        else:
            print(f"   ❌ Error: HTTP {response.status_code}")
            
    except Exception as e:
        print(f"   ❌ Error: {e}")
    
    print(f"\n🔧 INSTRUCTIONS FOR USER:")
    print(f"=" * 60)
    print(f"1. Clear your browser cache:")
    print(f"   - Press Ctrl+Shift+Delete (Windows) or Cmd+Shift+Delete (Mac)")
    print(f"   - Select 'Cached images and files'")
    print(f"   - Click 'Clear data'")
    print(f"")
    print(f"2. Hard refresh the page:")
    print(f"   - Press Ctrl+F5 (Windows) or Cmd+Shift+R (Mac)")
    print(f"")
    print(f"3. Test the search again:")
    print(f"   - Search for 'jaagmeent 173'")
    print(f"   - You should see exactly 1 result")
    print(f"")
    print(f"4. If you still see 244 results:")
    print(f"   - Check if you're using the correct URL")
    print(f"   - Try opening the page in an incognito/private window")
    print(f"   - Check if there are any browser extensions interfering")

if __name__ == "__main__":
    test_browser_cache_clear()
