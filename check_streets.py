#!/usr/bin/env python3
"""
Check unique street names in the data
"""

import sys
import os
sys.path.append('server')

from real_data_loader import RealDataLoader

def check_unique_streets():
    """Check unique street names in VHE data"""
    print("🔍 Checking unique street names in data...")
    
    # Load data
    loader = RealDataLoader()
    loader.load_all_data()
    
    # Get VHE data
    vhe_data = loader.get_vhe_geojson()
    features = vhe_data.get('features', [])
    
    print(f"Total VHE features: {len(features)}")
    
    # Collect unique street names
    unique_streets = set()
    street_counts = {}
    
    for feature in features:
        props = feature.get('properties', {})
        straatnaam = props.get('straatnaam', '')
        if straatnaam:
            unique_streets.add(straatnaam)
            street_counts[straatnaam] = street_counts.get(straatnaam, 0) + 1
    
    print(f"\nUnique street names found: {len(unique_streets)}")
    print("\nStreet names and counts:")
    for street in sorted(unique_streets):
        count = street_counts[street]
        print(f"  {street}: {count} addresses")

if __name__ == "__main__":
    check_unique_streets()
