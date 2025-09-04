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
from proximity_analyzer import ProximityAnalyzer
from address_nlp import address_nlp

class RealDataLoader:
    def __init__(self, sample_data_dir: str = "sample_data"):
        self.sample_data_dir = sample_data_dir
        self.cache = {}
        self.pand_data = {}
        self.vhe_data = {}
        self.csv_data = {}
        self.bouwblok_data = {}
        self.complex_data = {}
        self.proximity_analyzer = ProximityAnalyzer()
        
    def load_all_data(self):
        """Load all data files"""
        print("🔄 Loading real Almere data...")
        
        # Load all PAND data files
        self.load_all_pand_data()
        
        # Load all VHE data files
        self.load_all_vhe_data()
        
        # Load all CSV data files
        self.load_all_csv_data()
        
        # Load all bouwblok data files
        self.load_all_bouwblok_data()
        
        # Load all complex data files
        self.load_all_complex_data()
        
        print("✅ All data loaded successfully!")
        
        # Build proximity analysis
        self.build_proximity_analysis()
        
    def build_proximity_analysis(self):
        """Build proximity analysis between gebouw and prive buitenruimte shapes"""
        print("🧭 Building proximity analysis...")
        
        # Get PAND data
        pand_geojson = self.get_pand_geojson()
        
        # Add gebouw shapes to analyzer
        gebouw_count = 0
        prive_count = 0
        
        for feature in pand_geojson.get('features', []):
            properties = feature.get('properties', {})
            pand_type = properties.get('pand_type', '').lower()
            
            if 'gebouw' in pand_type:
                self.proximity_analyzer.add_gebouw_shape(
                    properties.get('pand_id', f"gebouw_{gebouw_count}"),
                    feature.get('geometry', {}),
                    properties
                )
                gebouw_count += 1
            elif 'prive buitenruimte' in pand_type:
                self.proximity_analyzer.add_prive_shape(
                    properties.get('pand_id', f"prive_{prive_count}"),
                    feature.get('geometry', {}),
                    properties
                )
                prive_count += 1
        
        print(f"✅ Added {gebouw_count} gebouw shapes and {prive_count} prive shapes for analysis")
        
        # Get orientation statistics
        stats = self.proximity_analyzer.get_orientation_statistics()
        print(f"📊 Orientation analysis: {stats['total_analyzed']} relationships found")
        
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
            
    def load_all_pand_data(self):
        """Load all PAND data files"""
        self.pand_data = {"type": "FeatureCollection", "features": []}
        
        # Find all PAND JSON files
        pand_files = [f for f in os.listdir(self.sample_data_dir) if f.endswith('.json') and 'pand' in f.lower()]
        
        for filename in pand_files:
            filepath = os.path.join(self.sample_data_dir, filename)
            try:
                with open(filepath, 'r', encoding='utf-8-sig') as f:
                    data = json.load(f)
                    if data.get('features'):
                        self.pand_data['features'].extend(data['features'])
                        print(f"✅ Loaded {len(data['features'])} PAND features from {filename}")
            except Exception as e:
                print(f"⚠️  Error loading {filename}: {e}")
        
        print(f"📊 Total PAND features loaded: {len(self.pand_data['features'])}")
    
    def load_all_vhe_data(self):
        """Load all VHE data files"""
        self.vhe_data = {"type": "FeatureCollection", "features": []}
        
        # Find all VHE JSON files
        vhe_files = [f for f in os.listdir(self.sample_data_dir) if f.endswith('.json') and 'vhe' in f.lower()]
        
        for filename in vhe_files:
            filepath = os.path.join(self.sample_data_dir, filename)
            try:
                with open(filepath, 'r', encoding='utf-8-sig') as f:
                    data = json.load(f)
                    if data.get('features'):
                        self.vhe_data['features'].extend(data['features'])
                        print(f"✅ Loaded {len(data['features'])} VHE features from {filename}")
            except Exception as e:
                print(f"⚠️  Error loading {filename}: {e}")
        
        print(f"📊 Total VHE features loaded: {len(self.vhe_data['features'])}")
    
    def load_all_csv_data(self):
        """Load all CSV data files"""
        self.csv_data = []
        
        # Find all CSV files
        csv_files = [f for f in os.listdir(self.sample_data_dir) if f.endswith('.csv')]
        
        for filename in csv_files:
            filepath = os.path.join(self.sample_data_dir, filename)
            try:
                with open(filepath, 'r', encoding='utf-8') as f:
                    reader = csv.DictReader(f, delimiter=';')
                    records = list(reader)
                    self.csv_data.extend(records)
                    print(f"✅ Loaded {len(records)} CSV records from {filename}")
            except Exception as e:
                print(f"⚠️  Error loading {filename}: {e}")
        
        print(f"📊 Total CSV records loaded: {len(self.csv_data)}")
    
    def load_all_bouwblok_data(self):
        """Load all bouwblok data files"""
        self.bouwblok_data = {"type": "FeatureCollection", "features": []}
        
        # Find all bouwblok JSON files
        bouwblok_files = [f for f in os.listdir(self.sample_data_dir) if f.endswith('.json') and 'bouwblok' in f.lower()]
        
        for filename in bouwblok_files:
            filepath = os.path.join(self.sample_data_dir, filename)
            try:
                with open(filepath, 'r', encoding='utf-8-sig') as f:
                    data = json.load(f)
                    if data.get('features'):
                        self.bouwblok_data['features'].extend(data['features'])
                        print(f"✅ Loaded {len(data['features'])} bouwblok features from {filename}")
            except Exception as e:
                print(f"⚠️  Error loading {filename}: {e}")
        
        print(f"📊 Total bouwblok features loaded: {len(self.bouwblok_data['features'])}")
    
    def load_all_complex_data(self):
        """Load all complex data files"""
        self.complex_data = {"type": "FeatureCollection", "features": []}
        
        # Find all complex JSON files
        complex_files = [f for f in os.listdir(self.sample_data_dir) if f.endswith('.json') and 'complex' in f.lower()]
        
        for filename in complex_files:
            filepath = os.path.join(self.sample_data_dir, filename)
            try:
                with open(filepath, 'r', encoding='utf-8-sig') as f:
                    data = json.load(f)
                    if data.get('features'):
                        self.complex_data['features'].extend(data['features'])
                        print(f"✅ Loaded {len(data['features'])} complex features from {filename}")
            except Exception as e:
                print(f"⚠️  Error loading {filename}: {e}")
        
        print(f"📊 Total complex features loaded: {len(self.complex_data['features'])}")
    
    # Keep the old individual methods for backward compatibility
    def load_pand_data(self):
        """Load PAND (building) data - legacy method"""
        self.load_all_pand_data()
            
    def load_vhe_data(self):
        """Load VHE (residential unit) data - legacy method"""
        self.load_all_vhe_data()
            
    def load_csv_data(self):
        """Load CSV data with additional information - legacy method"""
        self.load_all_csv_data()
            
    def load_bouwblok_data(self):
        """Load bouwblok data - legacy method"""
        self.load_all_bouwblok_data()
            
    def load_complex_data(self):
        """Load complex data - legacy method"""
        self.load_all_complex_data()
    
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
                geometry = style_feature.get('geometry')
                if geometry:
                    # Handle different geometry types
                    geometry_type = geometry.get('type')
                    
                    # Skip GeometryCollection for now (Huisnummer)
                    if geometry_type == 'GeometryCollection':
                        continue
                    
                    feature = {
                        "type": "Feature",
                        "geometry": geometry,
                        "properties": {
                            "pand_id": pand_id,
                            "pand_type": style_feature.get('properties', {}).get('SHP_Cat', 'Unknown'),
                            "complex": pand_props.get('Complex'),
                            "bouwblok": pand_props.get('Bouwblok'),
                            "lat": pand_props.get('SHP_lat'),
                            "long": pand_props.get('SHP_long'),
                            "name": f"PAND {pand_id} - {style_feature.get('properties', {}).get('SHP_Cat', 'Unknown')}",
                            "category": "pand_gebied",
                            "geometry_type": geometry_type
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
                            "straatnaam": vhe_props.get('Straatnaam', ''),
                            "huisnummer": vhe_props.get('Huisnummer', ''),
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
    
    def search_pand_data(self, query: str, parsed_query: Dict = None) -> Dict:
        """Search PAND data based on query and parsed NLP results"""
        data = self.get_pand_geojson()
        features = data.get('features', [])
        
        if not query:
            return data
            
        query_lower = query.lower()
        filtered_features = []
        category = parsed_query.get("category") if parsed_query else None
        
        # Handle different query types based on parsed category
        for feature in features:
            props = feature.get('properties', {})
            pand_type = props.get('pand_type', '').lower()
            complex_name = props.get('complex', '').lower()
            bouwblok_name = props.get('bouwblok', '').lower()
            pand_id = props.get('pand_id', '').lower()
            
            # If we have a specific category from NLP parsing
            if category == "pand_gebied" or category == "pand":
                if query_lower == "pand":
                    filtered_features.append(feature)
                elif query_lower in pand_id or query_lower in pand_type or query_lower in complex_name or query_lower in bouwblok_name:
                    filtered_features.append(feature)
            elif category == "gebouw" or category == "vbo_object":
                if "gebouw" in pand_type:
                    filtered_features.append(feature)
            elif category == "buitenruimte":
                if "prive buitenruimte" in pand_type:
                    filtered_features.append(feature)
            elif category == "complex":
                if query_lower in complex_name:
                    filtered_features.append(feature)
            elif category == "bouwblok":
                if query_lower in bouwblok_name:
                    filtered_features.append(feature)
            else:
                # Fallback: check all searchable fields
                searchable_text = f"{pand_id} {pand_type} {complex_name} {bouwblok_name}".lower()
                if query_lower in searchable_text:
                    filtered_features.append(feature)
        
        # If no results found with category-based filtering, try broader search
        if not filtered_features:
            for feature in features:
                props = feature.get('properties', {})
                pand_type = props.get('pand_type', '').lower()
                complex_name = props.get('complex', '').lower()
                bouwblok_name = props.get('bouwblok', '').lower()
                pand_id = props.get('pand_id', '').lower()
                
                # Check if query matches any field
                if (query_lower in pand_type or 
                    query_lower in complex_name or 
                    query_lower in bouwblok_name or
                    query_lower in pand_id):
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
            
        # Use enhanced address-based NLP search
        matches = address_nlp.search_by_address(query, features)
        
        # Convert back to GeoJSON format
        result_features = []
        for match in matches:
            # Remove internal search fields
            feature = {k: v for k, v in match.items() if not k.startswith('_')}
            result_features.append(feature)
        
        return {
            "type": "FeatureCollection",
            "features": result_features,
            "query": query,
            "search_type": "address_nlp",
            "total_matches": len(result_features)
        }
    
    def search_by_street_name(self, street_name: str) -> Dict:
        """Search by specific street name"""
        data = self.get_vhe_geojson()
        features = data.get('features', [])
        
        if not street_name:
            return {"type": "FeatureCollection", "features": []}
        
        # Use address NLP for street name search
        matches = address_nlp.search_by_address(street_name, features)
        
        result_features = []
        for match in matches:
            feature = {k: v for k, v in match.items() if not k.startswith('_')}
            result_features.append(feature)
        
        return {
            "type": "FeatureCollection",
            "features": result_features,
            "query": street_name,
            "search_type": "street_name",
            "total_matches": len(result_features)
        }
    
    def search_by_postal_code(self, postal_code: str) -> Dict:
        """Search by postal code"""
        data = self.get_vhe_geojson()
        features = data.get('features', [])
        
        if not postal_code:
            return {"type": "FeatureCollection", "features": []}
        
        # Use address NLP for postal code search
        matches = address_nlp.search_by_address(postal_code, features)
        
        result_features = []
        for match in matches:
            feature = {k: v for k, v in match.items() if not k.startswith('_')}
            result_features.append(feature)
        
        return {
            "type": "FeatureCollection",
            "features": result_features,
            "query": postal_code,
            "search_type": "postal_code",
            "total_matches": len(result_features)
        }
    
    def search_by_neighborhood(self, neighborhood: str) -> Dict:
        """Search by neighborhood/complex"""
        pand_data = self.get_pand_geojson()
        features = pand_data.get('features', [])
        
        if not neighborhood:
            return {"type": "FeatureCollection", "features": []}
        
        # Use address NLP for neighborhood search
        matches = address_nlp.search_by_neighborhood(neighborhood, features)
        
        result_features = []
        for match in matches:
            feature = {k: v for k, v in match.items() if not k.startswith('_')}
            result_features.append(feature)
        
        return {
            "type": "FeatureCollection",
            "features": result_features,
            "query": neighborhood,
            "search_type": "neighborhood",
            "total_matches": len(result_features)
        }
    
    def get_search_suggestions(self, partial_query: str, max_suggestions: int = 10) -> List[str]:
        """Get search suggestions based on partial query"""
        data = self.get_vhe_geojson()
        features = data.get('features', [])
        
        return address_nlp.get_search_suggestions(partial_query, features, max_suggestions)
    
    def get_statistics(self) -> Dict:
        """Get statistics about the loaded data"""
        pand_geojson = self.get_pand_geojson()
        vhe_geojson = self.get_vhe_geojson()
        
        pand_types = defaultdict(int)
        for feature in pand_geojson.get('features', []):
            pand_type = feature.get('properties', {}).get('pand_type', 'Unknown')
            pand_types[pand_type] += 1
        
        # Count unique complexes
        complexes = set()
        for feature in pand_geojson.get('features', []):
            complex_name = feature.get('properties', {}).get('complex', '')
            if complex_name:
                complexes.add(complex_name)
        
        # Count unique bouwblokken
        bouwblokken = set()
        for feature in pand_geojson.get('features', []):
            bouwblok = feature.get('properties', {}).get('bouwblok', '')
            if bouwblok:
                bouwblokken.add(bouwblok)
            
        return {
            "total_pand_features": len(pand_geojson.get('features', [])),
            "total_vhe_features": len(vhe_geojson.get('features', [])),
            "total_bouwblok_features": len(self.bouwblok_data.get('features', [])),
            "total_complex_features": len(self.complex_data.get('features', [])),
            "pand_types": dict(pand_types),
            "csv_records": len(self.csv_data),
            "unique_complexes": len(complexes),
            "unique_bouwblokken": len(bouwblokken),
            "complexes": list(complexes)[:5],  # Show first 5 complexes
            "data_areas": [
                "1132 Jaag-/Schapenmeent",
                "1130 + 1280 areas", 
                "1120 + 1272 areas",
                "1122 + 1271 areas"
            ]
        }
    
    def search_by_id(self, id_query: str) -> Dict:
        """Search by ID (PAND_ID, VHE_ID, VBO_ID)"""
        try:
            if not id_query or not id_query.strip():
                return {
                    "type": "FeatureCollection",
                    "features": [],
                    "query": id_query,
                    "count": 0
                }
            
            query_lower = id_query.lower().strip()
            features = []
            
            # Search in PAND data
            for feature in self.pand_data.get('features', []):
                properties = feature.get('properties', {})
                pand_id = str(properties.get('pand_id', '')).lower()
                
                if query_lower in pand_id:
                    feature_copy = feature.copy()
                    feature_copy['properties']['search_type'] = 'pand_id'
                    feature_copy['properties']['search_query'] = id_query
                    features.append(feature_copy)
            
            # Search in VHE data
            for feature in self.vhe_data.get('features', []):
                properties = feature.get('properties', {})
                vhe_id = str(properties.get('vhe_id', '')).lower()
                pand_id = str(properties.get('pand_id', '')).lower()
                
                if query_lower in vhe_id or query_lower in pand_id:
                    feature_copy = feature.copy()
                    feature_copy['properties']['search_type'] = 'vhe_id'
                    feature_copy['properties']['search_query'] = id_query
                    features.append(feature_copy)
            
            # Search in CSV data (if available)
            for record in self.csv_data:
                record_id = str(record.get('id', '')).lower()
                if query_lower in record_id:
                    # Convert CSV record to GeoJSON feature
                    feature = {
                        "type": "Feature",
                        "geometry": {
                            "type": "Point",
                            "coordinates": [0, 0]  # Default coordinates
                        },
                        "properties": {
                            **record,
                            "search_type": "csv_id",
                            "search_query": id_query
                        }
                    }
                    features.append(feature)
            
            return {
                "type": "FeatureCollection",
                "features": features,
                "query": id_query,
                "count": len(features)
            }
            
        except Exception as e:
            print(f"Error in ID search: {e}")
            return {
                "type": "FeatureCollection",
                "features": [],
                "query": id_query,
                "count": 0,
                "error": str(e)
            }

    def search_by_direction(self, direction_query: str) -> Dict:
        """Search for private outdoor spaces by direction relative to buildings"""
        try:
            results = self.proximity_analyzer.search_by_direction(direction_query)
            
            # Convert results to GeoJSON format
            features = []
            for result in results:
                # Get the actual prive shape from the analyzer to access centroid
                prive_shape = None
                for prive in self.proximity_analyzer.prive_shapes:
                    if prive['id'] == result['prive_id']:
                        prive_shape = prive
                        break
                
                if prive_shape is None:
                    continue
                
                # Create a feature for the prive shape using actual centroid coordinates
                feature = {
                    "type": "Feature",
                    "geometry": {
                        "type": "Point",
                        "coordinates": [
                            prive_shape['centroid'].x,
                            prive_shape['centroid'].y
                        ]
                    },
                    "properties": {
                        "pand_id": result['prive_id'],
                        "pand_type": result['prive_properties'].get('pand_type', 'Prive buitenruimte'),
                        "orientation": result['orientation'],
                        "nearest_gebouw": result['gebouw_id'],
                        "distance": round(result['orientation']['distance'], 4),
                        "direction": result['orientation']['intercardinal'],
                        "search_query": direction_query
                    }
                }
                features.append(feature)
            
            return {
                "type": "FeatureCollection",
                "features": features,
                "query": direction_query,
                "count": len(features)
            }
            
        except Exception as e:
            print(f"Error in direction search: {e}")
            return {
                "type": "FeatureCollection",
                "features": [],
                "query": direction_query,
                "count": 0,
                "error": str(e)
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
    print(f"   VHE 'jaagmeent' search: {len(vhe_search.get('features', []))} results")

if __name__ == "__main__":
    test_real_data()
