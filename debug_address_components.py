#!/usr/bin/env python3
"""
Debug address component extraction
"""

import sys
import os
sys.path.append('server')

from address_nlp import address_nlp

def debug_address_extraction():
    """Debug address component extraction"""
    print("🔍 Debugging Address Component Extraction...")
    
    test_queries = [
        "Jaagmeent 15",
        "Jaagmeent",
        "1312 AB",
        "Almere Haven",
        "Complex 1132",
        "Bouwblok A",
        "Amsterdamseweg 123",
        "1234 AB Amsterdam"
    ]
    
    for query in test_queries:
        print(f"\n📝 Query: '{query}'")
        components = address_nlp.extract_address_components(query)
        
        print("   Extracted components:")
        for key, value in components.items():
            if key != 'original_query':
                print(f"     {key}: {value}")
        
        # Check what street terms are available
        print(f"   Available street terms: {list(address_nlp.all_street_terms)[:10]}...")
        print(f"   Available city terms: {list(address_nlp.all_city_terms)[:10]}...")
        print(f"   Available neighborhood terms: {list(address_nlp.all_neighborhood_terms)[:10]}...")

def debug_data_matching():
    """Debug data matching with sample data"""
    print("\n🔍 Debugging Data Matching...")
    
    # Sample data structure based on what we saw in the test
    sample_vhe_data = [
        {
            "properties": {
                "address": "Oevergriend 49",
                "postal_code": "1356EC",
                "city": "Almere",
                "complex": "1120+1272 Oever-/Klip-/Wilgengriend",
                "bouwblok": "1120 Oever-/Wilgengriend"
            }
        },
        {
            "properties": {
                "address": "Jaagmeent 15",
                "postal_code": "1312AB",
                "city": "Almere",
                "complex": "1132 Complex",
                "bouwblok": "1132 A"
            }
        }
    ]
    
    test_queries = ["Jaagmeent", "Jaagmeent 15", "1312 AB", "Almere"]
    
    for query in test_queries:
        print(f"\n📝 Testing query: '{query}' with sample data")
        
        # Test address search
        matches = address_nlp.search_by_address(query, sample_vhe_data)
        print(f"   Address search matches: {len(matches)}")
        for match in matches:
            props = match.get('properties', {})
            score = match.get('_search_score', 0)
            reasons = match.get('_match_reasons', [])
            print(f"     {props.get('address', 'N/A')} - Score: {score}, Reasons: {reasons}")

if __name__ == "__main__":
    debug_address_extraction()
    debug_data_matching()
    print("\n✅ Debug completed!")
