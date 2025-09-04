#!/usr/bin/env python3
"""
Simple GeoJSON loader for sample data
"""

import json
import os
from typing import Dict, List, Optional

class GeoJSONLoader:
    def __init__(self, sample_data_dir: str = "sample_data"):
        self.sample_data_dir = sample_data_dir
        self.cache = {}
    
    def load_geojson_file(self, filename: str) -> Optional[Dict]:
        """Load a GeoJSON file from the sample data directory"""
        filepath = os.path.join(self.sample_data_dir, filename)
        
        if not os.path.exists(filepath):
            print(f"⚠️  File not found: {filepath}")
            return None
        
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
                print(f"✅ Loaded {len(data.get('features', []))} features from {filename}")
                return data
        except Exception as e:
            print(f"❌ Error loading {filename}: {e}")
            return None
    
    def get_pand_data(self) -> Dict:
        """Get PAND (flood areas) data"""
        if 'pand' not in self.cache:
            data = self.load_geojson_file('example_pand_gebieden.geojson')
            if data:
                self.cache['pand'] = data
            else:
                # Fallback to empty data
                self.cache['pand'] = {"type": "FeatureCollection", "features": []}
        
        return self.cache['pand']
    
    def get_vbo_data(self) -> Dict:
        """Get VBO (residential objects) data"""
        if 'vbo' not in self.cache:
            data = self.load_geojson_file('example_vbo_objects.geojson')
            if data:
                self.cache['vbo'] = data
            else:
                # Fallback to empty data
                self.cache['vbo'] = {"type": "FeatureCollection", "features": []}
        
        return self.cache['vbo']
    
    def search_pand_data(self, query: str) -> Dict:
        """Search PAND data based on query"""
        data = self.get_pand_data()
        features = data.get('features', [])
        
        # Simple text search in properties
        query_lower = query.lower()
        filtered_features = []
        
        for feature in features:
            props = feature.get('properties', {})
            searchable_text = f"{props.get('pand_id', '')} {props.get('pand_type', '')} {props.get('flood_risk_level', '')}".lower()
            
            if query_lower in searchable_text:
                filtered_features.append(feature)
        
        return {
            "type": "FeatureCollection",
            "features": filtered_features,
            "query": query
        }
    
    def search_vbo_data(self, query: str) -> Dict:
        """Search VBO data based on query"""
        data = self.get_vbo_data()
        features = data.get('features', [])
        
        # Simple text search in properties
        query_lower = query.lower()
        filtered_features = []
        
        for feature in features:
            props = feature.get('properties', {})
            searchable_text = f"{props.get('vbo_id', '')} {props.get('address', '')} {props.get('building_type', '')} {props.get('energy_label', '')}".lower()
            
            if query_lower in searchable_text:
                filtered_features.append(feature)
        
        return {
            "type": "FeatureCollection",
            "features": filtered_features,
            "query": query
        }

# Global loader instance
geojson_loader = GeoJSONLoader()

def test_loader():
    """Test the GeoJSON loader"""
    print("🧪 Testing GeoJSON Loader")
    print("=" * 50)
    
    # Test loading files
    pand_data = geojson_loader.get_pand_data()
    vbo_data = geojson_loader.get_vbo_data()
    
    print(f"📊 PAND features: {len(pand_data.get('features', []))}")
    print(f"📊 VBO features: {len(vbo_data.get('features', []))}")
    
    # Test search
    pand_search = geojson_loader.search_pand_data("flood risk")
    vbo_search = geojson_loader.search_vbo_data("energy")
    
    print(f"🔍 PAND search results: {len(pand_search.get('features', []))}")
    print(f"🔍 VBO search results: {len(vbo_search.get('features', []))}")

if __name__ == "__main__":
    test_loader()
