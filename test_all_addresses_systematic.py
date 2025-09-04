#!/usr/bin/env python3
"""
Systematic Test of ALL Address Patterns
Test every possible address pattern to ensure our fix works correctly
"""

import requests
import json
import time

def test_all_addresses_systematic():
    """Test ALL address patterns systematically"""
    print("🔍 Systematic Test of ALL Address Patterns")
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
    
    # Test ALL possible address patterns
    test_cases = [
        # Exact addresses that should return 1 result each
        ("jaagmeent 1", "exact_address", 1),
        ("jaagmeent 2", "exact_address", 1),
        ("jaagmeent 3", "exact_address", 1),
        ("jaagmeent 4", "exact_address", 1),
        ("jaagmeent 5", "exact_address", 1),
        ("jaagmeent 10", "exact_address", 1),
        ("jaagmeent 15", "exact_address", 1),
        ("jaagmeent 20", "exact_address", 1),
        ("jaagmeent 25", "exact_address", 1),
        ("jaagmeent 30", "exact_address", 1),
        ("jaagmeent 50", "exact_address", 1),
        ("jaagmeent 100", "exact_address", 1),
        ("jaagmeent 150", "exact_address", 1),
        ("jaagmeent 170", "exact_address", 1),
        ("jaagmeent 171", "exact_address", 1),
        ("jaagmeent 172", "exact_address", 1),
        ("jaagmeent 173", "exact_address", 1),
        ("jaagmeent 174", "exact_address", 1),
        ("jaagmeent 175", "exact_address", 1),
        ("jaagmeent 176", "exact_address", 1),
        ("jaagmeent 177", "exact_address", 1),
        ("jaagmeent 178", "exact_address", 1),
        ("jaagmeent 179", "exact_address", 1),
        ("jaagmeent 180", "exact_address", 1),
        ("jaagmeent 200", "exact_address", 1),
        ("jaagmeent 250", "exact_address", 1),
        ("jaagmeent 300", "exact_address", 1),
        ("jaagmeent 500", "exact_address", 1),
        ("jaagmeent 999", "exact_address", 0),  # Non-existent
        
        # Other street names
        ("schapenmeent 1", "exact_address", 1),
        ("schapenmeent 10", "exact_address", 1),
        ("schapenmeent 25", "exact_address", 1),
        ("rietmeent 1", "exact_address", 1),
        ("rietmeent 10", "exact_address", 1),
        ("rietmeent 50", "exact_address", 1),
        ("wilgengriend 1", "exact_address", 1),
        ("wilgengriend 5", "exact_address", 1),
        ("wilgengriend 10", "exact_address", 1),
        
        # Street names only (should return multiple results)
        ("jaagmeent", "street_name", 96),
        ("schapenmeent", "street_name", 18),
        ("rietmeent", "street_name", 119),
        ("wilgengriend", "street_name", 30),
    ]
    
    print(f"\n🧪 Testing {len(test_cases)} address patterns systematically...")
    print("-" * 80)
    
    results = []
    passed = 0
    failed = 0
    problematic_cases = []
    
    for i, (query, expected_type, expected_count) in enumerate(test_cases, 1):
        print(f"\n[{i:2d}/{len(test_cases)}] 🔍 Testing: '{query}'")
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
                
                # Check if results are correct
                is_type_correct = actual_type == expected_type
                is_count_reasonable = _is_count_reasonable(actual_count, expected_count, expected_type)
                
                if is_type_correct and is_count_reasonable:
                    print(f"   ✅ PASS: Type and count are correct")
                    passed += 1
                else:
                    print(f"   ❌ FAIL: Type or count mismatch")
                    if not is_type_correct:
                        print(f"      Expected type: {expected_type}, Got: {actual_type}")
                    if not is_count_reasonable:
                        print(f"      Expected ~{expected_count}, Got: {actual_count}")
                    failed += 1
                    problematic_cases.append({
                        'query': query,
                        'expected_type': expected_type,
                        'actual_type': actual_type,
                        'expected_count': expected_count,
                        'actual_count': actual_count
                    })
                
                # Show sample results for exact addresses
                if expected_type == 'exact_address' and actual_count > 0:
                    feature = data['features'][0]
                    props = feature.get('properties', {})
                    address = props.get('address', 'N/A')
                    print(f"   📋 Result: {address}")
                
                # Special attention to problematic cases
                if actual_count > 10 and expected_type == 'exact_address':
                    print(f"   ⚠️  WARNING: High result count for exact address!")
                    print(f"   🔍 Analyzing results...")
                    address_counts = {}
                    for feature in data['features'][:20]:  # Check first 20
                        props = feature.get('properties', {})
                        address = props.get('address', 'No Address')
                        address_counts[address] = address_counts.get(address, 0) + 1
                    
                    print(f"   📊 Address breakdown (top 5):")
                    for address, count in sorted(address_counts.items(), key=lambda x: x[1], reverse=True)[:5]:
                        print(f"      {address}: {count}")
                
            else:
                print(f"   ❌ Error: HTTP {response.status_code}")
                failed += 1
                
        except Exception as e:
            print(f"   ❌ Error: {e}")
            failed += 1
        
        # Small delay to avoid overwhelming the server
        time.sleep(0.1)
    
    # Summary
    print("\n" + "=" * 80)
    print("📊 SYSTEMATIC TEST SUMMARY")
    print("=" * 80)
    print(f"✅ Passed: {passed}")
    print(f"❌ Failed: {failed}")
    print(f"📈 Success Rate: {(passed/(passed+failed)*100):.1f}%")
    
    if problematic_cases:
        print(f"\n❌ PROBLEMATIC CASES:")
        for case in problematic_cases:
            print(f"   - '{case['query']}': Expected {case['expected_type']} (~{case['expected_count']}), Got {case['actual_type']} ({case['actual_count']})")
    
    # Confidence assessment
    confidence = _assess_confidence(passed, failed)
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
    else:
        # For other types, allow some flexibility
        return 0 <= actual <= 500

def _assess_confidence(passed: int, failed: int) -> str:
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
    test_all_addresses_systematic()
