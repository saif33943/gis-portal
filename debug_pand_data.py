#!/usr/bin/env python3
"""
Debug script to examine PAND data structure
"""

import json
import os

def debug_pand_data():
    print("🔍 Debugging PAND Data Structure")
    print("=" * 50)
    
    # Load the PAND data file
    filepath = "sample_data/GS_1132_pand (1).json"
    
    if not os.path.exists(filepath):
        print(f"❌ File not found: {filepath}")
        return
    
    with open(filepath, 'r', encoding='utf-8-sig') as f:
        data = json.load(f)
    
    print(f"📊 Total PAND features: {len(data.get('features', []))}")
    
    # Examine first few features
    for i, pand_feature in enumerate(data.get('features', [])[:3]):
        print(f"\n🏗️  PAND Feature {i+1}:")
        pand_props = pand_feature.get('properties', {})
        
        print(f"   PAND_ID: {pand_props.get('PAND_ID')}")
        print(f"   Complex: {pand_props.get('Complex')}")
        print(f"   Bouwblok: {pand_props.get('Bouwblok')}")
        
        # Check FeaturesWithStyle
        features_with_style = pand_props.get('FeaturesWithStyle', [])
        print(f"   FeaturesWithStyle count: {len(features_with_style)}")
        
        for j, style_feature in enumerate(features_with_style):
            print(f"     Style Feature {j+1}:")
            style_props = style_feature.get('properties', {})
            print(f"       SHP_Cat: {style_props.get('SHP_Cat')}")
            
            geometry = style_feature.get('geometry')
            if geometry:
                print(f"       Geometry type: {geometry.get('type')}")
                print(f"       Coordinates count: {len(geometry.get('coordinates', []))}")
                
                # Check if it's a polygon
                if geometry.get('type') == 'Polygon':
                    coords = geometry.get('coordinates', [])
                    if coords:
                        print(f"       Polygon points: {len(coords[0])}")
                        # Show first few coordinates
                        for k, coord in enumerate(coords[0][:3]):
                            print(f"         Point {k+1}: {coord}")
                        if len(coords[0]) > 3:
                            print(f"         ... and {len(coords[0]) - 3} more points")
            else:
                print(f"       No geometry found")
    
    # Count different SHP_Cat types
    print(f"\n📈 SHP_Cat Statistics:")
    shp_cats = {}
    total_features = 0
    
    for pand_feature in data.get('features', []):
        pand_props = pand_feature.get('properties', {})
        features_with_style = pand_props.get('FeaturesWithStyle', [])
        
        for style_feature in features_with_style:
            style_props = style_feature.get('properties', {})
            shp_cat = style_props.get('SHP_Cat', 'Unknown')
            shp_cats[shp_cat] = shp_cats.get(shp_cat, 0) + 1
            total_features += 1
    
    for shp_cat, count in shp_cats.items():
        percentage = (count / total_features) * 100
        print(f"   {shp_cat}: {count} ({percentage:.1f}%)")
    
    print(f"\n🎯 Total style features: {total_features}")

if __name__ == "__main__":
    debug_pand_data()
