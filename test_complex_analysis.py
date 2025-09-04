#!/usr/bin/env python3
"""
Test Complex Analysis
Analyze what complexes exist in the data and understand the search results
"""

import requests
import json
from collections import defaultdict

def analyze_complexes():
    """Analyze complexes in the data"""
    print("🔍 Analyzing Complexes in Data")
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
    
    # Get real PAND data to analyze complexes
    print("\n📊 Getting PAND data...")
    try:
        response = requests.get("http://localhost:8000/real-pand-data", headers=headers)
        if response.status_code == 200:
            data = response.json()
            features = data.get('features', [])
            
            # Analyze complexes
            complex_counts = defaultdict(int)
            complex_details = defaultdict(list)
            
            for feature in features:
                props = feature.get('properties', {})
                complex_name = props.get('complex', '')
                pand_type = props.get('pand_type', '')
                pand_id = props.get('pand_id', '')
                
                if complex_name:
                    complex_counts[complex_name] += 1
                    complex_details[complex_name].append({
                        'pand_id': pand_id,
                        'pand_type': pand_type
                    })
            
            print(f"\n🏘️  Complex Analysis:")
            print(f"   Total features: {len(features)}")
            print(f"   Features with complex: {sum(complex_counts.values())}")
            print(f"   Unique complexes: {len(complex_counts)}")
            
            print(f"\n📋 Complex Breakdown:")
            for complex_name, count in sorted(complex_counts.items(), key=lambda x: x[1], reverse=True):
                print(f"   {complex_name}: {count} features")
                
                # Show sample PAND types for this complex
                pand_types = set()
                for detail in complex_details[complex_name][:5]:  # First 5
                    pand_types.add(detail['pand_type'])
                print(f"      Types: {', '.join(pand_types)}")
            
            # Test specific complex search
            print(f"\n🧪 Testing 'complex 1132' search:")
            test_response = requests.post("http://localhost:8000/real-search", 
                                        json={"query": "complex 1132"}, 
                                        headers=headers)
            
            if test_response.status_code == 200:
                test_data = test_response.json()
                test_features = test_data.get('features', [])
                search_type = test_data.get('search_type', 'unknown')
                
                print(f"   Search Type: {search_type}")
                print(f"   Results: {len(test_features)}")
                
                # Analyze what complexes are in the results
                result_complexes = defaultdict(int)
                for feature in test_features:
                    props = feature.get('properties', {})
                    complex_name = props.get('complex', 'No Complex')
                    result_complexes[complex_name] += 1
                
                print(f"   Complexes in results:")
                for complex_name, count in sorted(result_complexes.items(), key=lambda x: x[1], reverse=True):
                    print(f"      {complex_name}: {count}")
                
                # Show sample results
                print(f"   Sample results:")
                for i, feature in enumerate(test_features[:5]):
                    props = feature.get('properties', {})
                    complex_name = props.get('complex', 'No Complex')
                    pand_id = props.get('pand_id', 'No ID')
                    pand_type = props.get('pand_type', 'No Type')
                    print(f"      {i+1}. {pand_id} - {pand_type} (Complex: {complex_name})")
            
        else:
            print(f"❌ Error getting PAND data: HTTP {response.status_code}")
            
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    analyze_complexes()
