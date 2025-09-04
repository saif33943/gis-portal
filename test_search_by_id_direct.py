#!/usr/bin/env python3
"""
Test search_by_id method directly
"""

import sys
import os
sys.path.append('server')

from real_data_loader import real_data_loader

def test_search_by_id():
    """Test the search_by_id method directly"""
    
    print("🔍 Testing search_by_id method directly...")
    
    # First, load all data
    print("📂 Loading data...")
    real_data_loader.load_all_data()
    
    # Check if method exists
    if hasattr(real_data_loader, 'search_by_id'):
        print("✅ search_by_id method exists")
        
        # Show available PAND IDs first
        print("\n📋 Available PAND IDs (first 10):")
        pand_features = real_data_loader.pand_data.get('features', [])
        for i, feature in enumerate(pand_features[:10]):
            props = feature.get('properties', {})
            pand_id = props.get('pand_id', 'N/A')
            print(f"   {i+1}: {pand_id} (length: {len(str(pand_id))})")
        
        # Test with first available PAND ID
        if pand_features:
            first_pand_id = pand_features[0].get('properties', {}).get('pand_id', '')
            print(f"\n🔍 Testing with actual PAND ID: {first_pand_id}")
            
            result = real_data_loader.search_by_id(str(first_pand_id))
            
            print(f"✅ search_by_id('{first_pand_id}') returned:")
            print(f"   Result count: {len(result.get('features', []))}")
            print(f"   Query: {result.get('query', 'N/A')}")
            print(f"   Count: {result.get('count', 'N/A')}")
            
            if len(result.get('features', [])) > 0:
                print("✅ search_by_id is working correctly")
                # Show first few features
                for i, feature in enumerate(result.get('features', [])[:3]):
                    props = feature.get('properties', {})
                    print(f"   Feature {i+1}: {props.get('pand_id', 'N/A')} - {props.get('search_type', 'N/A')}")
            else:
                print("❌ search_by_id returned no results")
        
        # Test with a 16-digit format (even if not in data)
        test_16_digit = "1234567890123456"
        print(f"\n🔍 Testing with 16-digit format: {test_16_digit}")
        
        result = real_data_loader.search_by_id(test_16_digit)
        
        print(f"✅ search_by_id('{test_16_digit}') returned:")
        print(f"   Result count: {len(result.get('features', []))}")
        print(f"   Query: {result.get('query', 'N/A')}")
        print(f"   Count: {result.get('count', 'N/A')}")
        
        # Check if data is loaded
        print(f"\n📊 Data Summary:")
        print(f"   PAND data features: {len(real_data_loader.pand_data.get('features', []))}")
        print(f"   VHE data features: {len(real_data_loader.vhe_data.get('features', []))}")
        print(f"   CSV data records: {len(real_data_loader.csv_data)}")
        
    else:
        print("❌ search_by_id method does not exist")

if __name__ == "__main__":
    test_search_by_id()

