#!/usr/bin/env python3
"""
Test NLP street name recognition
"""

import sys
sys.path.append('server')

from nlp import parse_query_spacy

def test_street_parsing():
    """Test if NLP parser recognizes street names"""
    print("🧠 Testing NLP Street Name Recognition")
    print("=" * 50)
    
    test_queries = [
        "rietmeent",
        "schapenmeent", 
        "jaagmeent",
        "test street",
        "gebouw",
        "complex 1132"
    ]
    
    for query in test_queries:
        print(f"\nQuery: '{query}'")
        try:
            parsed = parse_query_spacy(query)
            print(f"  Category: {parsed.get('category', 'None')}")
            print(f"  Location: {parsed.get('location', 'None')}")
            print(f"  Spatial Filter: {parsed.get('spatial_filter', 'None')}")
            
            if parsed.get('category') == 'street':
                print("  ✅ Recognized as street!")
            elif parsed.get('category'):
                print(f"  ℹ️  Recognized as {parsed.get('category')}")
            else:
                print("  ❌ Not recognized")
                
        except Exception as e:
            print(f"  ❌ Error parsing: {e}")

if __name__ == "__main__":
    test_street_parsing()
