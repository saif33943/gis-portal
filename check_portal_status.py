#!/usr/bin/env python3
"""
Comprehensive GIS Portal Status Check
Tests all aspects of the portal including server, database, authentication, and NLP
"""

import requests
import json
import time
from datetime import datetime

BASE_URL = "http://localhost:8000"

def check_server_health():
    """Check if the server is running and healthy"""
    print("🏥 Checking Server Health...")
    
    try:
        response = requests.get(f"{BASE_URL}/health", timeout=5)
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Server Status: {data.get('status', 'Unknown')}")
            print(f"   📝 Message: {data.get('message', 'No message')}")
            return True
        else:
            print(f"❌ Server Health Check Failed: HTTP {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Server Health Check Error: {e}")
        return False

def check_authentication():
    """Test authentication system"""
    print("\n🔐 Testing Authentication...")
    
    # Test login
    login_data = {
        "username": "admin",
        "password": "admin123"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/login", json=login_data, timeout=10)
        if response.status_code == 200:
            data = response.json()
            token = data.get('access_token')
            if token:
                print("✅ Login successful")
                print(f"   🔑 Token type: {data.get('token_type', 'Bearer')}")
                return token
            else:
                print("❌ No access token received")
                return None
        else:
            print(f"❌ Login failed: HTTP {response.status_code}")
            return None
    except Exception as e:
        print(f"❌ Authentication error: {e}")
        return None

def check_data_endpoints(token):
    """Check all data endpoints"""
    print("\n📊 Testing Data Endpoints...")
    
    headers = {"Authorization": f"Bearer {token}"}
    endpoints = [
        ("/pand-gebieden", "PAND Areas"),
        ("/vbo-objects", "VBO Objects"),
        ("/real-pand-data", "Real PAND Data"),
        ("/real-vhe-data", "Real VHE Data"),
        ("/real-data-stats", "Data Statistics"),
    ]
    
    results = {}
    for endpoint, name in endpoints:
        try:
            response = requests.get(f"{BASE_URL}{endpoint}", headers=headers, timeout=15)
            if response.status_code == 200:
                data = response.json()
                if 'features' in data:
                    count = len(data['features'])
                    print(f"✅ {name}: {count} features")
                    results[endpoint] = {"status": "success", "count": count}
                elif 'statistics' in data:
                    stats = data['statistics']
                    print(f"✅ {name}: {stats.get('total_features', 0)} total features")
                    results[endpoint] = {"status": "success", "stats": stats}
                else:
                    print(f"✅ {name}: Data received")
                    results[endpoint] = {"status": "success"}
            else:
                print(f"❌ {name}: HTTP {response.status_code}")
                results[endpoint] = {"status": "error", "code": response.status_code}
        except Exception as e:
            print(f"❌ {name}: Error - {e}")
            results[endpoint] = {"status": "error", "error": str(e)}
    
    return results

def check_nlp_functionality(token):
    """Test NLP search functionality"""
    print("\n🧠 Testing NLP Functionality...")
    
    headers = {"Authorization": f"Bearer {token}"}
    test_queries = [
        ("/search", {"query": "pand"}, "General PAND Search"),
        ("/direction-search", {"query": "north private buitenruimte"}, "Direction Search"),
        ("/address-search", {"query": "Jaagmeent"}, "Address Search"),
        ("/street-search", {"query": "Jaagmeent"}, "Street Search"),
        ("/postal-search", {"query": "1312AB"}, "Postal Search"),
        ("/neighborhood-search", {"query": "complex 1132"}, "Neighborhood Search"),
    ]
    
    results = {}
    for endpoint, data, name in test_queries:
        try:
            response = requests.post(f"{BASE_URL}{endpoint}", json=data, headers=headers, timeout=15)
            if response.status_code == 200:
                result = response.json()
                features = result.get('features', [])
                print(f"✅ {name}: {len(features)} results")
                results[endpoint] = {"status": "success", "count": len(features)}
            else:
                print(f"❌ {name}: HTTP {response.status_code}")
                results[endpoint] = {"status": "error", "code": response.status_code}
        except Exception as e:
            print(f"❌ {name}: Error - {e}")
            results[endpoint] = {"status": "error", "error": str(e)}
    
    return results

def check_search_suggestions(token):
    """Test search suggestions"""
    print("\n💡 Testing Search Suggestions...")
    
    headers = {"Authorization": f"Bearer {token}"}
    try:
        response = requests.get(f"{BASE_URL}/search-suggestions/jaag", headers=headers, timeout=10)
        if response.status_code == 200:
            data = response.json()
            # Check if response has the expected structure
            if isinstance(data, dict) and "suggestions" in data and "count" in data:
                print(f"✅ Search Suggestions: {data['count']} suggestions")
                return {"status": "success", "count": data['count']}
            else:
                print("❌ Search Suggestions: Invalid response format")
                return {"status": "error", "error": "Invalid format"}
        else:
            print(f"❌ Search Suggestions: HTTP {response.status_code}")
            return {"status": "error", "code": response.status_code}
    except Exception as e:
        print(f"❌ Search Suggestions: Error - {e}")
        return {"status": "error", "error": str(e)}

def check_api_documentation():
    """Check if API documentation is accessible"""
    print("\n📚 Testing API Documentation...")
    
    try:
        response = requests.get(f"{BASE_URL}/docs", timeout=10)
        if response.status_code == 200:
            print("✅ API Documentation accessible")
            return True
        else:
            print(f"❌ API Documentation: HTTP {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ API Documentation Error: {e}")
        return False

def generate_status_report(server_ok, auth_ok, data_results, nlp_results, suggestions_ok, docs_ok):
    """Generate a comprehensive status report"""
    print("\n" + "=" * 60)
    print("📋 COMPREHENSIVE PORTAL STATUS REPORT")
    print("=" * 60)
    print(f"🕒 Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    
    # Overall status
    total_checks = 6
    passed_checks = sum([
        1 if server_ok else 0,
        1 if auth_ok else 0,
        1 if any(r.get("status") == "success" for r in data_results.values()) else 0,
        1 if any(r.get("status") == "success" for r in nlp_results.values()) else 0,
        1 if suggestions_ok.get("status") == "success" else 0,
        1 if docs_ok else 0
    ])
    
    overall_percentage = (passed_checks / total_checks * 100) if total_checks > 0 else 0
    
    print("🏗️  INFRASTRUCTURE STATUS:")
    print(f"   {'✅' if server_ok else '❌'} Server Health")
    print(f"   {'✅' if auth_ok else '❌'} Authentication System")
    print(f"   {'✅' if docs_ok else '❌'} API Documentation")
    
    print("\n📊 DATA ENDPOINTS STATUS:")
    for endpoint, result in data_results.items():
        status = "✅" if result.get("status") == "success" else "❌"
        count = result.get("count", "N/A")
        print(f"   {status} {endpoint}: {count} features")
    
    print("\n🧠 NLP FUNCTIONALITY STATUS:")
    for endpoint, result in nlp_results.items():
        status = "✅" if result.get("status") == "success" else "❌"
        count = result.get("count", "N/A")
        print(f"   {status} {endpoint}: {count} results")
    
    print(f"\n💡 Search Suggestions: {'✅' if suggestions_ok.get('status') == 'success' else '❌'}")
    
    print("\n" + "-" * 60)
    print(f"OVERALL STATUS: {passed_checks}/{total_checks} ({overall_percentage:.1f}%)")
    
    if overall_percentage >= 90:
        print("🎉 Portal is fully operational!")
    elif overall_percentage >= 70:
        print("⚠️  Portal is mostly operational with minor issues")
    elif overall_percentage >= 50:
        print("🔧 Portal has significant issues but is partially functional")
    else:
        print("❌ Portal has critical issues and needs immediate attention")
    
    print("=" * 60)

def main():
    print("🔍 GIS Portal Comprehensive Status Check")
    print("=" * 50)
    
    # Check server health
    server_ok = check_server_health()
    if not server_ok:
        print("\n❌ Server is not responding. Please check if the portal is running.")
        return
    
    # Check authentication
    token = check_authentication()
    if not token:
        print("\n❌ Authentication failed. Cannot proceed with further tests.")
        return
    
    # Check data endpoints
    data_results = check_data_endpoints(token)
    
    # Check NLP functionality
    nlp_results = check_nlp_functionality(token)
    
    # Check search suggestions
    suggestions_ok = check_search_suggestions(token)
    
    # Check API documentation
    docs_ok = check_api_documentation()
    
    # Generate comprehensive report
    generate_status_report(server_ok, True, data_results, nlp_results, suggestions_ok, docs_ok)

if __name__ == "__main__":
    main()
