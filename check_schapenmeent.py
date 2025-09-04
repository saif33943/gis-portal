#!/usr/bin/env python3
import sys
sys.path.append('server')

from real_data_loader import RealDataLoader

# Load data
loader = RealDataLoader()
loader.load_all_data()

# Get VHE data
vhe_data = loader.get_vhe_geojson()
features = vhe_data.get('features', [])

print(f"Total VHE features: {len(features)}")

# Check for Schapenmeent
schapenmeent_features = []
all_streets = set()

for feature in features:
    props = feature.get('properties', {})
    straatnaam = props.get('straatnaam', '')
    all_streets.add(straatnaam)
    
    if 'schapenmeent' in straatnaam.lower():
        schapenmeent_features.append(feature)

print(f"VHEs on streets containing 'schapenmeent': {len(schapenmeent_features)}")

# Show first few results
for i, feature in enumerate(schapenmeent_features[:5]):
    props = feature.get('properties', {})
    print(f"  {i+1}. {props.get('address', 'N/A')} - Street: '{props.get('straatnaam', 'N/A')}'")

print(f"\nTotal unique streets in data: {len([s for s in all_streets if s])}")
print("First 10 street names:")
for street in sorted([s for s in all_streets if s])[:10]:
    print(f"  '{street}'")
