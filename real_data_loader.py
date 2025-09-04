#!/usr/bin/env python3
"""
Real Data Loader for Almere GIS Portal
Handles PAND, VHE, and CSV data integration
"""

import json
import csv
import os
from typing import Dict, List, Optional, Any
from collections import defaultdict

class RealDataLoader:
    def __init__(self, sample_data_dir: str = "sample_data"):
        self.sample_data_dir = sample_data_dir
        self.cache = {}
        self.pand_data = {}
        self.vhe_data = {}
        self.csv_data = {}
        self.bouwblok_data = {}
        self.complex_data = {}
        
    def load_all_data(self):
        """Load all data files"""
        print("🔄 Loading real Almere data...")
        
        # Load PAND data
        self.load_pand_data()
        
        # Load VHE data
        self.load_vhe_data()
        
        # Load CSV data
        self.load_csv_data()
        
        # Load bouwblok data
        self.load_bouwblok_data()
        
        # Load complex data
        self.load_complex_data()
        
        print("✅ All data loaded successfully!")
        
    def load_pand_data(self):
        """Load PAND (building) data"""
        filepath = os.path.join(self.sample_data_dir, "GS_1132_pand (1).json")
        if os.path.exists(filepath):
            with open(filepath, 'r', encoding='utf-8-sig') as f:
                data = json.load(f)
                self.pand_data = data
                print(f"✅ Loaded {len(data.get('features', []))} PAND features")
        else:
            print("⚠️  PAND data file not found")
            
    def load_vhe_data(self):
        """Load VHE (residential unit) data"""
        filepath = os.path.join(self.sample_data_dir, "GS_1132_vhe (1).json")
        if os.path.exists(filepath):
            with open(filepath, 'r', encoding='utf-8-sig') as f:
                data = json.load(f)
                self.vhe_data = data
                print(f"✅ Loaded {len(data.get('features', []))} VHE features")
        else:
            print("⚠️  VHE data file not found")
            
    def load_csv_data(self):
        """Load CSV data with additional information"""
        filepath = os.path.join(self.sample_data_dir, "1132 (1).csv")
        if os.path.exists(filepath):
            with open(filepath, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f, delimiter=';')
                self.csv_data = list(reader)
                print(f"✅ Loaded {len(self.csv_data)} CSV records")
        else:
            print("⚠️  CSV data file not found")
            
    def load_bouwblok_data(self):
        """Load bouwblok data"""
        filepath = os.path.join(self.sample_data_dir, "GS_1132_bouwblok (1).json")
        if os.path.exists(filepath):
            with open(filepath, 'r', encoding='utf-8-sig') as f:
                data = json.load(f)
                self.bouwblok_data = data
                print(f"✅ Loaded {len(data.get('features', []))} bouwblok features")
        else:
            print("⚠️  Bouwblok data file not found")
            
    def load_complex_data(self):
        """Load complex data"""
        filepath = os.path.join(self.sample_data_dir, "GS_1132_complex (1).json")
        if os.path.exists(filepath):
            with open(filepath, 'r', encoding='utf-8-sig') as f:
                data = json.load(f)
                self.complex_data = data
                print(f"✅ Loaded {len(data.get('features', []))} complex features")
        else:
            print("⚠️  Complex data file not found")
    
    def get_pand_geojson(self) -> Dict:
        """Convert PAND data to GeoJSON format"""
        if not self.pand_data:
            return {"type": "FeatureCollection", "features": []}
            
        features = []
        for pand_feature in self.pand_data.get('features', []):
            pand_props = pand_feature.get('properties', {})
            pand_id = pand_props.get('PAND_ID')
            
            # Extract geometry from FeaturesWithStyle
            features_with_style = pand_props.get('FeaturesWithStyle', [])
            for style_feature in features_with_style:
                if style_feature.get('geometry'):
                    feature = {
                        "type": "Feature",
                        "geometry": style_feature['geometry'],
                        "properties": {
                            "pand_id": pand_id,
                            "pand_type": style_feature.get('properties', {}).get('SHP_Cat', 'Unknown'),
                            "complex": pand_props.get('Complex'),
                            "bouwblok": pand_props.get('Bouwblok'),
                            "lat": pand_props.get('SHP_lat'),
                            "long": pand_props.get('SHP_long'),
                            "name": f"PAND {pand_id} - {style_feature.get('properties', {}).get('SHP_Cat', 'Unknown')}",
                            "category": "pand_gebied"
                        }
                    }
                    features.append(feature)
                    
        return {"type": "FeatureCollection", "features": features}
    
    def get_vhe_geojson(self) -> Dict:
        """Convert VHE data to GeoJSON format"""
        if not self.vhe_data:
            return {"type": "FeatureCollection", "features": []}
            
        features = []
        for vhe_feature in self.vhe_data.get('features', []):
            vhe_props = vhe_feature.get('properties', {})
            
            # Create point geometry from lat/long
            lat = vhe_props.get('SHP_lat')
            long = vhe_props.get('SHP_long')
            
            if lat and long:
                try:
                    lat = float(lat)
                    long = float(long)
                    
                    feature = {
                        "type": "Feature",
                        "geometry": {
                            "type": "Point",
                            "coordinates": [long, lat]
                        },
                        "properties": {
                            "vhe_id": vhe_props.get('VHE'),
                            "vbo_id": vhe_props.get('VBO_ID'),
                            "pand_id": vhe_props.get('PAND_ID'),
                            "straatnaam": vhe_props.get('Straatnaam'),
                            "address": f"{vhe_props.get('Straatnaam', '')} {vhe_props.get('Huisnummer', '')}",
                            "postal_code": vhe_props.get('Postcode'),
                            "city": vhe_props.get('Woonplaats'),
                            "complex": vhe_props.get('Complex'),
                            "bouwblok": vhe_props.get('Bouwblok'),
                            "name": f"VHE {vhe_props.get('VHE', '')} - {vhe_props.get('Straatnaam', '')} {vhe_props.get('Huisnummer', '')}",
                            "category": "vbo_object",
                            "building_type": "residential",
                            "energy_label": "A",  # Default value
                            "occupancy_status": "occupied"
                        }
                    }
                    features.append(feature)
                except (ValueError, TypeError):
                    continue
                    
        return {"type": "FeatureCollection", "features": features}
    
    def search_pand_data(self, query: str) -> Dict:
        """Search PAND data based on query"""
        data = self.get_pand_geojson()
        features = data.get('features', [])
        
        if not query:
            return data
            
        query_lower = query.lower()
        filtered_features = []
        
        for feature in features:
            props = feature.get('properties', {})
            searchable_text = f"{props.get('pand_id', '')} {props.get('pand_type', '')} {props.get('complex', '')} {props.get('bouwblok', '')}".lower()
            
            if query_lower in searchable_text:
                filtered_features.append(feature)
        
        return {
            "type": "FeatureCollection",
            "features": filtered_features,
            "query": query
        }
    
    def search_vhe_data(self, query: str) -> Dict:
        """Search VHE data based on query"""
        data = self.get_vhe_geojson()
        features = data.get('features', [])
        
        if not query:
            return data
            
        query_lower = query.lower()
        filtered_features = []
        
        for feature in features:
            props = feature.get('properties', {})
            searchable_text = f"{props.get('vhe_id', '')} {props.get('address', '')} {props.get('postal_code', '')} {props.get('complex', '')}".lower()
            
            if query_lower in searchable_text:
                filtered_features.append(feature)
        
        return {
            "type": "FeatureCollection",
            "features": filtered_features,
            "query": query
        }
    
    def get_statistics(self) -> Dict:
        """Get statistics about the loaded data"""
        pand_geojson = self.get_pand_geojson()
        vhe_geojson = self.get_vhe_geojson()
        
        pand_types = defaultdict(int)
        for feature in pand_geojson.get('features', []):
            pand_type = feature.get('properties', {}).get('pand_type', 'Unknown')
            pand_types[pand_type] += 1
            
        return {
            "total_pand_features": len(pand_geojson.get('features', [])),
            "total_vhe_features": len(vhe_geojson.get('features', [])),
            "pand_types": dict(pand_types),
            "csv_records": len(self.csv_data),
            "complex_name": "1132 Jaag-/Schapenmeent"
        }

# Global loader instance
real_data_loader = RealDataLoader()

def test_real_data():
    """Test the real data loader"""
    print("🧪 Testing Real Data Loader")
    print("=" * 50)
    
    # Load all data
    real_data_loader.load_all_data()
    
    # Get statistics
    stats = real_data_loader.get_statistics()
    print(f"\n📊 Statistics:")
    print(f"   PAND features: {stats['total_pand_features']}")
    print(f"   VHE features: {stats['total_vhe_features']}")
    print(f"   CSV records: {stats['csv_records']}")
    print(f"   Complex: {stats['complex_name']}")
    
    print(f"\n🏗️  PAND Types:")
    for pand_type, count in stats['pand_types'].items():
        print(f"   {pand_type}: {count}")
    
    # Test search
    pand_search = real_data_loader.search_pand_data("gebouw")
    vhe_search = real_data_loader.search_vhe_data("jaagmeent")
    
    print(f"\n🔍 Search Results:")
    print(f"   PAND 'gebouw' search: {len(pand_search.get('features', []))} results")
    print(f"   VHE 'straatnaam' search: {len(vhe_search.get('features', []))} results")

if __name__ == "__main__":
    test_real_data()
