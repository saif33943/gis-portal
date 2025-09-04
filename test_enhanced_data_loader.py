#!/usr/bin/env python3
"""
Test script for the enhanced data loader
"""

import sys
import os
sys.path.append('server')

from enhanced_data_loader import EnhancedDataLoader

def test_enhanced_data_loader():
    """Test the enhanced data loader"""
    print("🧪 Testing Enhanced Data Loader...")
    
    # Initialize data loader
    loader = EnhancedDataLoader("sample_data")
    
    # Load all data
    print("📂 Loading data files...")
    success = loader.load_all_data()
    
    if not success:
        print("❌ Failed to load data")
        return False
    
    print(f"✅ Data loaded successfully!")
    print(f"   📊 VHE Units: {len(loader.vhe_units)}")
    print(f"   🏗️  PAND Buildings: {len(loader.pand_buildings)}")
    print(f"   🏘️  Bouwblok Blocks: {len(loader.bouwblok_blocks)}")
    print(f"   🏢 Complex Areas: {len(loader.complex_areas)}")
    print(f"   🎯 GLB Files: {len(loader.glb_files)}")
    
    # Test VHE with 3D models
    vhes_with_3d = loader.get_vhes_with_3d_models()
    print(f"   🎨 VHE with 3D models: {len(vhes_with_3d)}")
    
    # Test some sample data
    if loader.vhe_units:
        sample_vhe_id = list(loader.vhe_units.keys())[0]
        sample_vhe = loader.get_vhe_by_id(sample_vhe_id)
        print(f"\n📋 Sample VHE: {sample_vhe_id}")
        print(f"   Address: {sample_vhe.address['straatnaam']} {sample_vhe.address['huisnummer']}")
        print(f"   Coordinates: {sample_vhe.coordinates}")
        print(f"   Has 3D model: {sample_vhe.glb_data is not None}")
        
        if sample_vhe.glb_data:
            print(f"   GLB file: {sample_vhe.glb_data['file_path']}")
    
    # Test GeoJSON generation
    print("\n🗺️  Testing GeoJSON generation...")
    vhe_geojson = loader.get_geojson_for_vhes()
    pand_geojson = loader.get_geojson_for_pands()
    
    print(f"   VHE GeoJSON features: {len(vhe_geojson['features'])}")
    print(f"   PAND GeoJSON features: {len(pand_geojson['features'])}")
    
    # Test 3D models data
    print("\n🎨 Testing 3D models data...")
    models_data = loader.get_3d_models_data()
    print(f"   VHE 3D models: {len(models_data['vhe_models'])}")
    print(f"   PAND 3D models: {len(models_data['pand_models'])}")
    print(f"   Bouwblok 3D models: {len(models_data['bouwblok_models'])}")
    print(f"   Complex 3D models: {len(models_data['complex_models'])}")
    
    # Test relationships
    print("\n🔗 Testing relationships...")
    if loader.pand_buildings:
        sample_pand_id = list(loader.pand_buildings.keys())[0]
        vhes_in_pand = loader.get_vhes_by_pand(sample_pand_id)
        print(f"   VHEs in PAND {sample_pand_id}: {len(vhes_in_pand)}")
    
    if loader.bouwblok_blocks:
        sample_bouwblok_id = list(loader.bouwblok_blocks.keys())[0]
        vhes_in_bouwblok = loader.get_vhes_by_bouwblok(sample_bouwblok_id)
        print(f"   VHEs in Bouwblok {sample_bouwblok_id}: {len(vhes_in_bouwblok)}")
    
    if loader.complex_areas:
        sample_complex_id = list(loader.complex_areas.keys())[0]
        vhes_in_complex = loader.get_vhes_by_complex(sample_complex_id)
        print(f"   VHEs in Complex {sample_complex_id}: {len(vhes_in_complex)}")
    
    print("\n✅ Enhanced Data Loader test completed successfully!")
    return True

if __name__ == "__main__":
    test_enhanced_data_loader()
