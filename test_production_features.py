import requests
import json
import time

# Test configuration
BASE_URL = "http://localhost:8000"
API_URL = f"{BASE_URL}"

def test_authentication():
    """Test JWT authentication system"""
    print("🔐 Testing Authentication System")
    print("=" * 50)
    
    # Test login with valid credentials
    login_data = {
        "username": "admin",
        "password": "admin123"
    }
    
    response = requests.post(f"{API_URL}/login", json=login_data)
    if response.status_code == 200:
        token_data = response.json()
        token = token_data["access_token"]
        print(f"✅ Login successful - Token received: {token[:20]}...")
        
        # Test protected endpoint
        headers = {"Authorization": f"Bearer {token}"}
        me_response = requests.get(f"{API_URL}/me", headers=headers)
        if me_response.status_code == 200:
            user_data = me_response.json()
            print(f"✅ User profile retrieved: {user_data['username']} ({user_data['role']})")
        else:
            print(f"❌ Failed to get user profile: {me_response.status_code}")
            
        return token
    else:
        print(f"❌ Login failed: {response.status_code}")
        return None

def test_thematic_layers(token):
    """Test thematic layer endpoints"""
    print("\n🏢 Testing Thematic Layers")
    print("=" * 50)
    
    headers = {"Authorization": f"Bearer {token}"}
    
    # Test buildings endpoint
    print("Testing buildings endpoint...")
    buildings_response = requests.get(f"{API_URL}/buildings", headers=headers)
    if buildings_response.status_code == 200:
        buildings_data = buildings_response.json()
        print(f"✅ Buildings retrieved: {len(buildings_data['features'])} buildings")
        
        # Show sample building data
        if buildings_data['features']:
            building = buildings_data['features'][0]['properties']
            print(f"   Sample: {building['name']} - Energy Label: {building['energy_label']}")
    else:
        print(f"❌ Buildings endpoint failed: {buildings_response.status_code}")
    
    # Test infrastructure endpoint
    print("Testing infrastructure endpoint...")
    infra_response = requests.get(f"{API_URL}/infrastructure", headers=headers)
    if infra_response.status_code == 200:
        infra_data = infra_response.json()
        print(f"✅ Infrastructure retrieved: {len(infra_data['features'])} assets")
        
        # Show sample infrastructure data
        if infra_data['features']:
            infra = infra_data['features'][0]['properties']
            print(f"   Sample: {infra['name']} - Type: {infra['asset_type']} - Condition: {infra['condition_rating']}/5")
    else:
        print(f"❌ Infrastructure endpoint failed: {infra_response.status_code}")

def test_role_based_access(token):
    """Test role-based access control"""
    print("\n🔒 Testing Role-Based Access Control")
    print("=" * 50)
    
    headers = {"Authorization": f"Bearer {token}"}
    
    # Test maintenance endpoint (requires inspector role)
    print("Testing maintenance endpoint (requires inspector role)...")
    maintenance_response = requests.get(f"{API_URL}/maintenance", headers=headers)
    if maintenance_response.status_code == 200:
        maintenance_data = maintenance_response.json()
        print(f"✅ Maintenance data retrieved: {len(maintenance_data['features'])} records")
        
        if maintenance_data['features']:
            maint = maintenance_data['features'][0]['properties']
            print(f"   Sample: {maint['maintenance_type']} - Status: {maint['status']} - Priority: {maint['priority']}")
    elif maintenance_response.status_code == 403:
        print("❌ Access denied - requires inspector role")
    else:
        print(f"❌ Maintenance endpoint failed: {maintenance_response.status_code}")
    
    # Test stats endpoint (requires analyst role)
    print("Testing stats endpoint (requires analyst role)...")
    stats_response = requests.get(f"{API_URL}/stats", headers=headers)
    if stats_response.status_code == 200:
        stats_data = stats_response.json()
        print(f"✅ Statistics retrieved:")
        print(f"   Buildings: {stats_data['buildings']['total']} total, {stats_data['buildings']['energy_efficient']} energy efficient")
        print(f"   Maintenance: {stats_data['maintenance']['total']} total, {stats_data['maintenance']['pending']} pending")
    elif stats_response.status_code == 403:
        print("❌ Access denied - requires analyst role")
    else:
        print(f"❌ Stats endpoint failed: {stats_response.status_code}")

def test_search_with_caching(token):
    """Test search functionality with caching"""
    print("\n🔍 Testing Search with Caching")
    print("=" * 50)
    
    headers = {"Authorization": f"Bearer {token}"}
    
    # Test search queries
    test_queries = [
        "parks near Almere",
        "wildlife sanctuaries in Flevoland",
        "heritage sites around Lelystad"
    ]
    
    for query in test_queries:
        print(f"Testing query: '{query}'")
        
        # First request (should hit database)
        start_time = time.time()
        response1 = requests.post(f"{API_URL}/search", json={"query": query}, headers=headers)
        time1 = time.time() - start_time
        
        if response1.status_code == 200:
            data1 = response1.json()
            print(f"   ✅ First request: {len(data1['features'])} results in {time1:.3f}s")
            
            # Second request (should hit cache)
            start_time = time.time()
            response2 = requests.post(f"{API_URL}/search", json={"query": query}, headers=headers)
            time2 = time.time() - start_time
            
            if response2.status_code == 200:
                data2 = response2.json()
                print(f"   ✅ Second request: {len(data2['features'])} results in {time2:.3f}s")
                
                if time2 < time1:
                    print(f"   🚀 Cache working! Speedup: {time1/time2:.1f}x faster")
                else:
                    print(f"   ⚠️  Cache may not be working as expected")
        else:
            print(f"   ❌ Search failed: {response1.status_code}")

def test_database_content():
    """Test database content and sample data"""
    print("\n🗄️  Testing Database Content")
    print("=" * 50)
    
    # Test without authentication to see if we can access health
    response = requests.get(f"{API_URL}/health")
    if response.status_code == 200:
        print("✅ Database connection healthy")
    else:
        print(f"❌ Database connection failed: {response.status_code}")

def main():
    """Run all tests"""
    print("🧪 GIS Portal Production Features Test Suite")
    print("=" * 60)
    
    # Test database connection first
    test_database_content()
    
    # Test authentication
    token = test_authentication()
    
    if token:
        # Test thematic layers
        test_thematic_layers(token)
        
        # Test role-based access
        test_role_based_access(token)
        
        # Test search with caching
        test_search_with_caching(token)
        
        print("\n🎉 All tests completed!")
        print("\n📋 Summary of Production Features:")
        print("✅ JWT Authentication with role-based access")
        print("✅ Thematic layers (buildings, infrastructure, maintenance)")
        print("✅ Redis caching for improved performance")
        print("✅ Dutch sample data for Almere/Flevoland region")
        print("✅ Energy labels and building maintenance tracking")
        print("✅ Infrastructure asset management")
        print("✅ Role-based API endpoints (Admin, Analyst, Inspector)")
        
        print("\n🔑 Test Users:")
        print("   admin/admin123 - Full access")
        print("   analyst/analyst123 - Analytics access")
        print("   inspector/inspector123 - Maintenance access")
        
        print("\n🌐 Access URLs:")
        print(f"   Web Interface: http://localhost:3000")
        print(f"   API Documentation: http://localhost:8000/docs")
        print(f"   pgAdmin: http://localhost:5050 (admin@example.com/admin123)")
    else:
        print("❌ Authentication failed - cannot test protected endpoints")

if __name__ == "__main__":
    main()
