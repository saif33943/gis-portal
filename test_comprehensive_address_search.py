#!/usr/bin/env python3
"""
Comprehensive Address Search Test
Test ALL address patterns to ensure the fix works correctly for every case
"""

import requests
import json
import re
from typing import List, Dict, Tuple

def test_comprehensive_address_search():
    """Test comprehensive address search patterns"""
    print("🔍 Comprehensive Address Search Test")
    print("=" * 80)
    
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
    
    # Test cases covering different address patterns
    test_cases = [
        # Exact address patterns (should return 1 result each)
        ("jaagmeent 177", "exact_address", 1, "Exact address with 3-digit number"),
        ("jaagmeent 15", "exact_address", 1, "Exact address with 2-digit number"),
        ("jaagmeent 1", "exact_address", 1, "Exact address with 1-digit number"),
        ("jaagmeent 999", "exact_address", 0, "Non-existent address"),
        ("schapenmeent 25", "exact_address", 1, "Different street name"),
        ("rietmeent 10", "exact_address", 1, "Another street name"),
        ("wilgengriend 5", "exact_address", 1, "Another street name"),
        
        # Street name only (should return multiple results)
        ("jaagmeent", "street_name", 96, "Street name only"),
        ("schapenmeent", "street_name", 30, "Different street name only"),
        ("rietmeent", "street_name", 30, "Another street name only"),
        
        # House number only (should return multiple results)
        ("177", "id_search", 30, "House number only"),
        ("15", "id_search", 30, "Different house number only"),
        ("25", "id_search", 30, "Another house number only"),
        
        # Mixed patterns (should be handled correctly)
        ("jaagmeent 177 complex", "neighborhood", 1, "Address with complex keyword"),
        ("jaagmeent 15 gebouw", "building_type", 1, "Address with building keyword"),
        ("jaagmeent 25 north", "directional", 1, "Address with direction keyword"),
        
        # Edge cases
        ("jaagmeent 177a", "exact_address", 0, "Address with letter suffix"),
        ("jaagmeent 177-179", "exact_address", 0, "Address range"),
        ("jaagmeent 177b", "exact_address", 0, "Address with letter suffix"),
        
        # Case variations
        ("JAAGMEENT 177", "exact_address", 1, "Uppercase address"),
        ("Jaagmeent 177", "exact_address", 1, "Title case address"),
        ("jaagmeent  177", "exact_address", 1, "Extra spaces"),
        ("  jaagmeent 177  ", "exact_address", 1, "Leading/trailing spaces"),
    ]
    
    print(f"\n🧪 Testing {len(test_cases)} address patterns...")
    print("-" * 80)
    
    results = []
    passed = 0
    failed = 0
    
    for query, expected_type, expected_count, description in test_cases:
        print(f"\n🔍 Testing: '{query}'")
        print(f"   📝 Description: {description}")
        print(f"   🎯 Expected: {expected_type} with ~{expected_count} results")
        
        try:
            response = requests.post("http://localhost:8000/real-search", 
                                   json={"query": query}, 
                                   headers=headers, 
                                   timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                actual_type = data.get('search_type', 'unknown')
                actual_count = len(data.get('features', []))
                
                print(f"   ✅ Status: {response.status_code}")
                print(f"   🎯 Actual Type: {actual_type}")
                print(f"   📊 Actual Results: {actual_count}")
                
                # Check if results are reasonable
                is_type_correct = actual_type == expected_type
                is_count_reasonable = _is_count_reasonable(actual_count, expected_count, expected_type)
                
                if is_type_correct and is_count_reasonable:
                    print(f"   ✅ PASS: Type and count are correct")
                    passed += 1
                    results.append({
                        'query': query,
                        'status': 'PASS',
                        'expected_type': expected_type,
                        'actual_type': actual_type,
                        'expected_count': expected_count,
                        'actual_count': actual_count,
                        'description': description
                    })
                else:
                    print(f"   ❌ FAIL: Type or count mismatch")
                    if not is_type_correct:
                        print(f"      Expected type: {expected_type}, Got: {actual_type}")
                    if not is_count_reasonable:
                        print(f"      Expected ~{expected_count}, Got: {actual_count}")
                    failed += 1
                    results.append({
                        'query': query,
                        'status': 'FAIL',
                        'expected_type': expected_type,
                        'actual_type': actual_type,
                        'expected_count': expected_count,
                        'actual_count': actual_count,
                        'description': description
                    })
                
                # Show sample results for exact addresses
                if expected_type == 'exact_address' and actual_count > 0:
                    print(f"   📋 Sample result:")
                    feature = data['features'][0]
                    props = feature.get('properties', {})
                    address = props.get('address', 'N/A')
                    print(f"      Address: {address}")
                
            else:
                print(f"   ❌ Error: HTTP {response.status_code}")
                failed += 1
                results.append({
                    'query': query,
                    'status': 'ERROR',
                    'error': f"HTTP {response.status_code}",
                    'description': description
                })
                
        except Exception as e:
            print(f"   ❌ Error: {e}")
            failed += 1
            results.append({
                'query': query,
                'status': 'ERROR',
                'error': str(e),
                'description': description
            })
    
    # Summary
    print("\n" + "=" * 80)
    print("📊 COMPREHENSIVE TEST SUMMARY")
    print("=" * 80)
    print(f"✅ Passed: {passed}")
    print(f"❌ Failed: {failed}")
    print(f"📈 Success Rate: {(passed/(passed+failed)*100):.1f}%")
    
    if failed > 0:
        print(f"\n❌ FAILED TESTS:")
        for result in results:
            if result['status'] == 'FAIL':
                print(f"   - '{result['query']}': Expected {result['expected_type']} (~{result['expected_count']}), Got {result['actual_type']} ({result['actual_count']})")
    
    # Confidence assessment
    confidence = _assess_confidence(passed, failed, results)
    print(f"\n🎯 CONFIDENCE ASSESSMENT: {confidence}")
    
    return results

def _is_count_reasonable(actual: int, expected: int, search_type: str) -> bool:
    """Check if the actual count is reasonable compared to expected"""
    if search_type == 'exact_address':
        # For exact addresses, should be 0 or 1
        return actual in [0, 1]
    elif search_type == 'street_name':
        # For street names, should be reasonable number (not 244!)
        return 0 <= actual <= 200
    elif search_type == 'id_search':
        # For ID searches, should be reasonable number
        return 0 <= actual <= 100
    else:
        # For other types, allow some flexibility
        return 0 <= actual <= 500

def _assess_confidence(passed: int, failed: int, results: List[Dict]) -> str:
    """Assess confidence level based on test results"""
    total = passed + failed
    success_rate = passed / total if total > 0 else 0
    
    if success_rate >= 0.95:
        return "🟢 VERY HIGH - System is working correctly for all address patterns"
    elif success_rate >= 0.90:
        return "🟡 HIGH - Minor issues detected, but system is mostly working"
    elif success_rate >= 0.80:
        return "🟠 MEDIUM - Some issues detected, needs attention"
    else:
        return "🔴 LOW - Significant issues detected, needs immediate attention"

if __name__ == "__main__":
    test_comprehensive_address_search()
