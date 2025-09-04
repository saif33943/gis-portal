#!/usr/bin/env python3
"""
Simple test for search_by_id method
"""

import sys
import os
sys.path.append('server')

from real_data_loader import real_data_loader

def test_search_by_id():
    """Test the search_by_id method directly"""
    
    print("🔍 Testing search_by_id method directly...")
    
    # Check if method exists
    if hasattr(real_data_loader, 'search_by_id'):
        print("✅ search_by_id method exists")
        
        # Test the method
        result = real_data_loader.search_by_id("12345")
        
        print(f"✅ search_by_id('12345') returned:")
        print(f"   Result count: {len(result.get('features', []))}")
        print(f"   Query: {result.get('query', 'N/A')}")
        print(f"   Count: {result.get('count', 'N/A')}")
        
        if len(result.get('features', [])) > 0:
            print("✅ search_by_id is working correctly")
        else:
            print("❌ search_by_id returned no results")
    else:
        print("❌ search_by_id method does not exist")

if __name__ == "__main__":
    test_search_by_id()

