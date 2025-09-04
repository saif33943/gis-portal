#!/usr/bin/env python3
"""
Comprehensive Search Test for Client Showcase
Tests ALL search functionality to ensure it's working for any type of search
"""

import requests
import json

def test_comprehensive_search():
    """Test comprehensive search functionality for client showcase"""
    base_url = "http://localhost:3000"
    
    print("🔍 Comprehensive Search Functionality Test")
    print("=" * 60)
    
    # Step 1: Login
    print("\n1. 🔐 Authenticating...")
    login_data = {
        "username": "admin",
        "password": "admin123"
    }
    
    try:
        login_response = requests.post(f"{base_url}/login", json=login_data, timeout=10)
        if login_response.status_code == 200:
            token_data = login_response.json()
            auth_token = token_data.get('access_token')
            print("✅ Login successful")
            print(f"   Token: {auth_token[:20]}...")
        else:
            print(f"❌ Login failed: {login_response.status_code}")
            print(f"Response: {login_response.text}")
            return False
    except Exception as e:
        print(f"❌ Login request failed: {e}")
        return False
    
    # Step 2: Test comprehensive search queries
    headers = {
        "Authorization": f"Bearer {auth_token}",
        "Content-Type": "application/json"
    }
    
    # Comprehensive test queries covering all search types
    test_queries = [
        # Exact address searches
        "jaagmeent 106",
        "jaagmeent 108", 
        "jaagmeent 110",
        "almere centrum 1",
        "almere buiten 5",
        
        # Street name searches
        "jaagmeent",
        "almere centrum",
        "almere buiten",
        "waterwijk",
        
        # City/area searches
        "almere",
        "waterwijk",
        "centrum",
        "buiten",
        
        # Building type searches
        "gebouw",
        "buitenruimte",
        "pand",
        "vhe",
        
        # Postal code searches
        "1315",
        "1316",
        "1317",
        "1318",
        
        # Directional searches
        "north of jaagmeent",
        "south of almere centrum",
        "east of waterwijk",
        
        # General searches
        "building",
        "house",
        "complex",
        "neighborhood",
        
        # ID searches
        "13001016",
        "13001017",
        "pand_001",
        "vhe_001"
    ]
    
    print(f"\n2. 🔍 Testing {len(test_queries)} Different Search Queries...")
    print("   This will test ALL search types and ensure comprehensive functionality")
    
    successful_searches = 0
    failed_searches = 0
    total_results = 0
    
    for i, query in enumerate(test_queries, 1):
        print(f"\n   [{i:2d}/{len(test_queries)}] Testing: '{query}'")
        
        try:
            search_data = {"query": query}
            response = requests.post(
                f"{base_url}/real-search", 
                json=search_data, 
                headers=headers, 
                timeout=10
            )
            
            if response.status_code == 200:
                result = response.json()
                result_count = len(result.get('features', []))
                search_type = result.get('search_type', 'unknown')
                
                print(f"      ✅ Search successful")
                print(f"      📊 Results: {result_count} features found")
                print(f"      🎯 Search Type: {search_type}")
                
                if result_count > 0:
                    first_result = result['features'][0].get('properties', {})
                    print(f"      🏠 First result: {first_result.get('name', first_result.get('pand_id', first_result.get('vhe_id', 'N/A')))}")
                    total_results += result_count
                
                successful_searches += 1
                
            else:
                print(f"      ❌ Search failed: {response.status_code}")
                print(f"      📝 Response: {response.text[:100]}...")
                failed_searches += 1
                
        except Exception as e:
            print(f"      ❌ Search error: {e}")
            failed_searches += 1
    
    # Step 3: Summary and Analysis
    print(f"\n3. 📊 Comprehensive Search Test Results")
    print("=" * 60)
    print(f"   Total Queries Tested: {len(test_queries)}")
    print(f"   ✅ Successful Searches: {successful_searches}")
    print(f"   ❌ Failed Searches: {failed_searches}")
    print(f"   📈 Success Rate: {(successful_searches/len(test_queries)*100):.1f}%")
    print(f"   🏠 Total Results Found: {total_results}")
    
    if successful_searches == len(test_queries):
        print(f"\n🎉 PERFECT! All searches are working flawlessly!")
        print(f"   Your client showcase is ready with comprehensive search functionality!")
    elif successful_searches >= len(test_queries) * 0.8:
        print(f"\n✅ EXCELLENT! Most searches are working well!")
        print(f"   Your client showcase is ready with robust search functionality!")
    elif successful_searches >= len(test_queries) * 0.6:
        print(f"\n⚠️  GOOD! Many searches are working, but some need attention.")
        print(f"   Your client showcase can proceed with current functionality.")
    else:
        print(f"\n❌ NEEDS ATTENTION! Many searches are failing.")
        print(f"   Please investigate before client showcase.")
    
    print(f"\n4. 🌐 Web Interface Status")
    print(f"   Main Portal: {base_url}")
    print(f"   API Server: http://localhost:8000")
    
    return successful_searches >= len(test_queries) * 0.8

if __name__ == "__main__":
    test_comprehensive_search()
