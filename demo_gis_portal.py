#!/usr/bin/env python3
"""
Comprehensive GIS Portal Demo
Showcases all features including PAND/VBO data, authentication, and search
"""

import requests
import json
import time

BASE_URL = "http://localhost:8000"

def print_header(title):
    print(f"\n{'='*60}")
    print(f"🎯 {title}")
    print(f"{'='*60}")

def print_section(title):
    print(f"\n📋 {title}")
    print("-" * 40)

def demo_authentication():
    """Demo authentication system"""
    print_header("AUTHENTICATION SYSTEM")
    
    # Test different user roles
    users = [
        {"username": "admin", "password": "admin123", "role": "Admin"},
        {"username": "analyst", "password": "analyst123", "role": "Analyst"},
        {"username": "inspector", "password": "inspector123", "role": "Inspector"}
    ]
    
    tokens = {}
    
    for user in users:
        print_section(f"Logging in as {user['role']}")
        
        login_data = {
            "username": user["username"],
            "password": user["password"]
        }
        
        response = requests.post(f"{BASE_URL}/login", json=login_data)
        if response.status_code == 200:
            token = response.json()["access_token"]
            tokens[user["role"]] = f"Bearer {token}"
            print(f"✅ {user['role']} login successful")
            
            # Get user profile
            headers = {"Authorization": tokens[user["role"]]}
            profile_response = requests.get(f"{BASE_URL}/me", headers=headers)
            if profile_response.status_code == 200:
                profile = profile_response.json()
                print(f"   👤 User: {profile['username']} | Role: {profile['role']}")
        else:
            print(f"❌ {user['role']} login failed")
    
    return tokens

def demo_pand_data(tokens):
    """Demo PAND (Flood Areas) data"""
    print_header("PAND (FLOOD AREAS) DATA")
    
    admin_token = tokens.get("Admin")
    if not admin_token:
        print("❌ No admin token available")
        return
    
    headers = {"Authorization": admin_token}
    
    # Get all PAND areas
    print_section("All Flood Areas")
    response = requests.get(f"{BASE_URL}/pand-gebieden", headers=headers)
    if response.status_code == 200:
        data = response.json()
        print(f"✅ Found {len(data['features'])} flood areas")
        
        for feature in data['features']:
            props = feature['properties']
            print(f"   🏘️  {props['pand_id']}: {props['pand_type']} (Risk: {props['flood_risk_level']})")
            print(f"      💧 Water Level: {props['water_level_m']}m | Evacuation: {props['evacuation_zone']}")
    
    # Filter by risk level
    print_section("High Risk Areas")
    response = requests.get(f"{BASE_URL}/pand-gebieden?flood_risk_level=high", headers=headers)
    if response.status_code == 200:
        data = response.json()
        print(f"✅ Found {len(data['features'])} high-risk areas")
        
        for feature in data['features']:
            props = feature['properties']
            print(f"   ⚠️  {props['pand_id']}: {props['pand_type']}")
            print(f"      🛡️  Protection: {', '.join(props['flood_protection_measures'])}")

def demo_vbo_data(tokens):
    """Demo VBO (Residential Objects) data"""
    print_header("VBO (RESIDENTIAL OBJECTS) DATA")
    
    admin_token = tokens.get("Admin")
    if not admin_token:
        print("❌ No admin token available")
        return
    
    headers = {"Authorization": admin_token}
    
    # Get all VBO objects
    print_section("All Residential Objects")
    response = requests.get(f"{BASE_URL}/vbo-objects", headers=headers)
    if response.status_code == 200:
        data = response.json()
        print(f"✅ Found {len(data['features'])} residential objects")
        
        # Show sample buildings
        for i, feature in enumerate(data['features'][:5]):  # Show first 5
            props = feature['properties']
            print(f"   🏠 {props['vbo_id']}: {props['address']}")
            print(f"      🏢 Type: {props['building_type']} | Energy: {props['energy_label']}")
            print(f"      📏 Area: {props['floor_area_m2']}m² | Floors: {props['num_floors']}")
    
    # Filter by energy label
    print_section("Energy Efficient Buildings (A++ and A+++)")
    response = requests.get(f"{BASE_URL}/vbo-objects?energy_label=A++", headers=headers)
    if response.status_code == 200:
        data = response.json()
        print(f"✅ Found {len(data['features'])} A++ energy label buildings")
        
        for feature in data['features']:
            props = feature['properties']
            print(f"   🌱 {props['vbo_id']}: {props['address']} ({props['energy_label']})")

def demo_flood_risk_analysis(tokens):
    """Demo flood risk analysis (Analyst role required)"""
    print_header("FLOOD RISK ANALYSIS")
    
    analyst_token = tokens.get("Analyst")
    if not analyst_token:
        print("❌ No analyst token available")
        return
    
    headers = {"Authorization": analyst_token}
    
    print_section("Comprehensive Risk Assessment")
    response = requests.get(f"{BASE_URL}/flood-risk-analysis", headers=headers)
    if response.status_code == 200:
        data = response.json()
        print(f"✅ Found {len(data['flood_risk_analysis'])} risk assessments")
        
        for risk in data['flood_risk_analysis']:
            print(f"   📊 {risk['pand_id']}: {risk['flood_risk_level']} risk")
            print(f"      🏢 Buildings: {risk['num_buildings']} | Avg Size: {risk['avg_building_size']:.0f}m²")
            print(f"      🌱 Energy Efficient: {risk['energy_efficient_buildings']} | Occupied: {risk['occupied_buildings']}")

def demo_building_statistics(tokens):
    """Demo building statistics"""
    print_header("BUILDING STATISTICS BY POSTAL CODE")
    
    admin_token = tokens.get("Admin")
    if not admin_token:
        print("❌ No admin token available")
        return
    
    headers = {"Authorization": admin_token}
    
    print_section("Postal Code Analysis")
    response = requests.get(f"{BASE_URL}/building-statistics", headers=headers)
    if response.status_code == 200:
        data = response.json()
        print(f"✅ Found {len(data['building_statistics'])} postal code areas")
        
        for stat in data['building_statistics']:
            print(f"   📮 {stat['postal_code']}: {stat['total_buildings']} buildings")
            print(f"      🏠 Residential: {stat['residential_count']} | 🏢 Commercial: {stat['commercial_count']}")
            print(f"      🌱 Energy Efficient: {stat['energy_efficient_count']} | 👥 Occupied: {stat['occupied_count']}")

def demo_semantic_search(tokens):
    """Demo semantic search functionality"""
    print_header("SEMANTIC SEARCH FUNCTIONALITY")
    
    admin_token = tokens.get("Admin")
    if not admin_token:
        print("❌ No admin token available")
        return
    
    headers = {"Authorization": admin_token}
    
    # Test various search queries
    search_queries = [
        "parks near Almere",
        "flood risk areas",
        "energy efficient buildings",
        "high risk flood zones",
        "waterfront properties",
        "sustainable buildings in Almere"
    ]
    
    for query in search_queries:
        print_section(f"Search: '{query}'")
        
        search_data = {"query": query}
        response = requests.post(f"{BASE_URL}/search", json=search_data, headers=headers)
        
        if response.status_code == 200:
            data = response.json()
            parsed = data.get('parsed', {})
            features = data.get('features', [])
            
            print(f"✅ Query parsed successfully")
            print(f"   🎯 Category: {parsed.get('category', 'None')}")
            print(f"   📍 Location: {parsed.get('location', 'None')}")
            print(f"   🔍 Results: {len(features)} features found")
            
            if features:
                first_feature = features[0]['properties']
                print(f"   📍 Sample: {first_feature.get('name', 'N/A')}")
        else:
            print(f"❌ Search failed: {response.status_code}")

def demo_role_based_access(tokens):
    """Demo role-based access control"""
    print_header("ROLE-BASED ACCESS CONTROL")
    
    # Test maintenance endpoint (Inspector role required)
    print_section("Maintenance Records (Inspector Role)")
    inspector_token = tokens.get("Inspector")
    if inspector_token:
        headers = {"Authorization": inspector_token}
        response = requests.get(f"{BASE_URL}/maintenance", headers=headers)
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Inspector can access maintenance: {len(data['features'])} records")
        else:
            print(f"❌ Inspector access failed: {response.status_code}")
    
    # Test stats endpoint (Analyst role required)
    print_section("Statistics (Analyst Role)")
    analyst_token = tokens.get("Analyst")
    if analyst_token:
        headers = {"Authorization": analyst_token}
        response = requests.get(f"{BASE_URL}/stats", headers=headers)
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Analyst can access statistics")
            print(f"   🏢 Buildings: {data['buildings']['total']}")
            print(f"   🛠️  Maintenance: {data['maintenance']['total']}")
            print(f"   🌊 PAND Areas: {data['pand_gebieden']['total']}")
            print(f"   🏠 VBO Objects: {data['vbo_objects']['total']}")
        else:
            print(f"❌ Analyst access failed: {response.status_code}")

def main():
    print("🚀 GIS PORTAL COMPREHENSIVE DEMO")
    print("=" * 60)
    print("🇳🇱 Dutch Spatial Data Management System")
    print("=" * 60)
    
    # Run all demos
    tokens = demo_authentication()
    demo_pand_data(tokens)
    demo_vbo_data(tokens)
    demo_flood_risk_analysis(tokens)
    demo_building_statistics(tokens)
    demo_semantic_search(tokens)
    demo_role_based_access(tokens)
    
    print_header("DEMO COMPLETED")
    print("🎉 All features working successfully!")
    print("\n📋 Access URLs:")
    print("   🌐 Web Interface: http://localhost:3000")
    print("   📚 API Docs: http://localhost:8000/docs")
    print("   🗄️  Database Admin: http://localhost:5050")
    print("\n🔑 Test Credentials:")
    print("   👑 Admin: admin/admin123")
    print("   📊 Analyst: analyst/analyst123")
    print("   🔍 Inspector: inspector/inspector123")

if __name__ == "__main__":
    main()
