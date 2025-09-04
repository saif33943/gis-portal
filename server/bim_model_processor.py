#!/usr/bin/env python3
"""
BIM Model Processor for Revit Files
Handles Revit file processing and geolocation mapping
"""

import os
import json
import shutil
from typing import Dict, List, Optional, Tuple
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

class BIMModelProcessor:
    def __init__(self, sample_data_path: str = "sample_data"):
        """Initialize BIM model processor"""
        self.sample_data_path = sample_data_path
        self.bim_models_path = "bim_models"
        self.processed_models_path = "processed_models"
        
        # Create directories if they don't exist
        os.makedirs(self.bim_models_path, exist_ok=True)
        os.makedirs(self.processed_models_path, exist_ok=True)
    
    def register_revit_model(self, revit_file: str, complex_id: str) -> Dict:
        """Register a Revit model with its location data"""
        try:
            # Get complex data for location
            complex_data = self._load_complex_data(complex_id)
            if not complex_data:
                raise ValueError(f"Complex data not found for {complex_id}")
            
            # Copy Revit file to BIM models directory
            source_path = os.path.join(self.sample_data_path, revit_file)
            dest_path = os.path.join(self.bim_models_path, revit_file)
            
            if not os.path.exists(source_path):
                raise FileNotFoundError(f"Revit file not found: {source_path}")
            
            shutil.copy2(source_path, dest_path)
            
            # Create model metadata
            model_metadata = {
                "model_id": f"revit_{complex_id}",
                "model_name": f"Complex {complex_id} - {complex_data['Complex']}",
                "building_name": complex_data['Complex'],
                "revit_file_path": dest_path,
                "complex_id": complex_id,
                "location": {
                    "latitude": float(complex_data['SHP_lat']),
                    "longitude": float(complex_data['SHP_long']),
                    "address": complex_data['Complex']
                },
                "metadata": {
                    "organization": complex_data.get('Organisatie', ''),
                    "province": complex_data.get('Provincie', ''),
                    "municipality": complex_data.get('Gemeente', ''),
                    "show_3d_model": complex_data.get('Show_3Dmodel', 'no'),
                    "display_level": complex_data.get('Display_level', ''),
                    "photogallery": {
                        "image_file": complex_data.get('Photogallery_img_file', ''),
                        "caption": complex_data.get('Photogallery_img_caption', ''),
                        "display_name": complex_data.get('Photogallery_displayname', '')
                    }
                },
                "file_info": {
                    "original_name": revit_file,
                    "file_size": os.path.getsize(dest_path),
                    "file_type": "Revit",
                    "registration_date": datetime.now().isoformat()
                },
                "processing_status": "registered",
                "conversion_status": "pending"
            }
            
            # Save metadata
            metadata_path = os.path.join(self.processed_models_path, f"{complex_id}_metadata.json")
            with open(metadata_path, 'w') as f:
                json.dump(model_metadata, f, indent=2)
            
            logger.info(f"✅ Registered Revit model for complex {complex_id}")
            return model_metadata
            
        except Exception as e:
            logger.error(f"❌ Error registering Revit model: {e}")
            raise
    
    def get_model_by_complex(self, complex_id: str) -> Optional[Dict]:
        """Get BIM model metadata by complex ID"""
        try:
            metadata_path = os.path.join(self.processed_models_path, f"{complex_id}_metadata.json")
            if os.path.exists(metadata_path):
                with open(metadata_path, 'r') as f:
                    return json.load(f)
            return None
        except Exception as e:
            logger.error(f"❌ Error getting model by complex: {e}")
            return None
    
    def get_model_by_pand(self, pand_id: str) -> Optional[Dict]:
        """Get BIM model metadata by PAND ID"""
        try:
            # Load PAND data to find complex
            pand_data = self._load_pand_data(pand_id)
            if pand_data and 'Complex' in pand_data:
                complex_id = self._extract_complex_id(pand_data['Complex'])
                return self.get_model_by_complex(complex_id)
            return None
        except Exception as e:
            logger.error(f"❌ Error getting model by PAND: {e}")
            return None
    
    def get_model_by_vhe(self, vhe_id: str) -> Optional[Dict]:
        """Get BIM model metadata by VHE ID"""
        try:
            # Load VHE data to find complex
            vhe_data = self._load_vhe_data(vhe_id)
            if vhe_data and 'Complex' in vhe_data:
                complex_id = self._extract_complex_id(vhe_data['Complex'])
                return self.get_model_by_complex(complex_id)
            return None
        except Exception as e:
            logger.error(f"❌ Error getting model by VHE: {e}")
            return None
    
    def get_all_registered_models(self) -> List[Dict]:
        """Get all registered BIM models"""
        try:
            models = []
            for filename in os.listdir(self.processed_models_path):
                if filename.endswith('_metadata.json'):
                    metadata_path = os.path.join(self.processed_models_path, filename)
                    with open(metadata_path, 'r') as f:
                        models.append(json.load(f))
            return models
        except Exception as e:
            logger.error(f"❌ Error getting all models: {e}")
            return []
    
    def _load_complex_data(self, complex_id: str) -> Optional[Dict]:
        """Load complex data from JSON file"""
        try:
            complex_file = f"GS_{complex_id}_complex (1).json"
            complex_path = os.path.join(self.sample_data_path, complex_file)
            
            if os.path.exists(complex_path):
                with open(complex_path, 'r', encoding='utf-8-sig') as f:
                    data = json.load(f)
                    if data['features']:
                        return data['features'][0]['properties']
            return None
        except Exception as e:
            logger.error(f"❌ Error loading complex data: {e}")
            return None
    
    def _load_pand_data(self, pand_id: str) -> Optional[Dict]:
        """Load PAND data from JSON file"""
        try:
            # Search in all PAND files
            for filename in os.listdir(self.sample_data_path):
                if filename.startswith('GS_') and 'pand' in filename and filename.endswith('.json'):
                    pand_path = os.path.join(self.sample_data_path, filename)
                    with open(pand_path, 'r', encoding='utf-8-sig') as f:
                        data = json.load(f)
                        for feature in data.get('features', []):
                            if feature.get('properties', {}).get('PAND_ID') == pand_id:
                                return feature['properties']
            return None
        except Exception as e:
            logger.error(f"❌ Error loading PAND data: {e}")
            return None
    
    def _load_vhe_data(self, vhe_id: str) -> Optional[Dict]:
        """Load VHE data from JSON file"""
        try:
            # Search in all VHE files
            for filename in os.listdir(self.sample_data_path):
                if filename.startswith('GS_') and 'vhe' in filename and filename.endswith('.json'):
                    vhe_path = os.path.join(self.sample_data_path, filename)
                    with open(vhe_path, 'r', encoding='utf-8-sig') as f:
                        data = json.load(f)
                        for feature in data.get('features', []):
                            if feature.get('properties', {}).get('VHE_ID') == vhe_id:
                                return feature['properties']
            return None
        except Exception as e:
            logger.error(f"❌ Error loading VHE data: {e}")
            return None
    
    def _extract_complex_id(self, complex_name: str) -> str:
        """Extract complex ID from complex name"""
        # Example: "1132 Jaag-/Schapenmeent" -> "1132"
        return complex_name.split()[0]
    
    def get_models_for_location(self, lat: float, lon: float, radius_m: float = 100) -> List[Dict]:
        """Get BIM models within a radius of a location"""
        try:
            models = self.get_all_registered_models()
            nearby_models = []
            
            for model in models:
                model_lat = model['location']['latitude']
                model_lon = model['location']['longitude']
                
                # Calculate distance (simple approximation)
                distance = self._calculate_distance(lat, lon, model_lat, model_lon)
                
                if distance <= radius_m:
                    model['distance_m'] = distance
                    nearby_models.append(model)
            
            return sorted(nearby_models, key=lambda x: x['distance_m'])
        except Exception as e:
            logger.error(f"❌ Error getting models for location: {e}")
            return []
    
    def _calculate_distance(self, lat1: float, lon1: float, lat2: float, lon2: float) -> float:
        """Calculate distance between two points in meters (Haversine formula)"""
        import math
        
        R = 6371000  # Earth's radius in meters
        
        lat1_rad = math.radians(lat1)
        lat2_rad = math.radians(lat2)
        delta_lat = math.radians(lat2 - lat1)
        delta_lon = math.radians(lon2 - lon1)
        
        a = (math.sin(delta_lat / 2) ** 2 + 
             math.cos(lat1_rad) * math.cos(lat2_rad) * 
             math.sin(delta_lon / 2) ** 2)
        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
        
        return R * c

# Global instance
bim_processor = BIMModelProcessor()

def register_complex_1132():
    """Register the complex 1132 Revit model"""
    try:
        print("🏗️ Registering Complex 1132 Revit Model...")
        
        # Register the Revit model
        model_metadata = bim_processor.register_revit_model("1132.rvt", "1132")
        
        print(f"✅ Successfully registered model:")
        print(f"   Model ID: {model_metadata['model_id']}")
        print(f"   Building: {model_metadata['building_name']}")
        print(f"   Location: {model_metadata['location']['latitude']}, {model_metadata['location']['longitude']}")
        print(f"   File: {model_metadata['file_info']['original_name']}")
        print(f"   Size: {model_metadata['file_info']['file_size'] / (1024*1024):.1f} MB")
        
        return model_metadata
        
    except Exception as e:
        print(f"❌ Error registering model: {e}")
        return None

if __name__ == "__main__":
    # Register the complex 1132 model
    register_complex_1132()
