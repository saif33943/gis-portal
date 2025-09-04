#!/usr/bin/env python3
"""
Test Search Type Identification
Check what search type is being identified for different queries
"""

import sys
import os
sys.path.append('server')

from main import _identify_search_type, parse_query_spacy

def test_search_type_identification():
    """Test search type identification"""
    print("🔍 Testing Search Type Identification")
    print("=" * 50)
    
    test_queries = [
        "jaagmeent 173",
        "jaagmeent 15", 
        "north-east",
        "complex 1132",
        "jaagmeent",
        "1312 AB"
    ]
    
    for query in test_queries:
        print(f"\n🧪 Testing: '{query}'")
        
        try:
            # Parse query with NLP
            parsed = parse_query_spacy(query)
            print(f"   📝 Parsed: {parsed}")
            
            # Identify search type
            search_type = _identify_search_type(query, parsed)
            print(f"   🎯 Search Type: {search_type}")
            
            if search_type == 'exact_address':
                print(f"   ✅ Correct: Should return 1 result")
            elif search_type == 'directional':
                print(f"   ⚠️  Directional: Will return many results")
            else:
                print(f"   ℹ️  Other type: {search_type}")
                
        except Exception as e:
            print(f"   ❌ Error: {e}")

if __name__ == "__main__":
    test_search_type_identification()
