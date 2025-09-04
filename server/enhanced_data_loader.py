import json
import os
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
from pathlib import Path
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class VHEUnit:
    """Represents a VHE (Verblijfseenheid) - the smallest unit"""
    vhe_id: str
    vbo_id: str
    pand_id: str
    bouwblok: str
    complex: str
    address: Dict[str, str]  # straatnaam, huisnummer, postcode, woonplaats
    coordinates: Tuple[float, float]  # lat, long
    glb_data: Optional[Dict[str, any]] = None  # GLB file info
    geometry: Optional[Dict] = None

@dataclass
class PANDBuilding:
    """Represents a PAND (Building)"""
    pand_id: str
    vbo_ids: List[str]
    bouwblok: str
    complex: str
    coordinates: Tuple[float, float]
    geometry: Optional[Dict] = None
    glb_data: Optional[Dict[str, any]] = None

@dataclass
class BouwblokBlock:
    """Represents a Bouwblok (Building Block)"""
    bouwblok_id: str
    complex: str
    coordinates: Tuple[float, float]
    geometry: Optional[Dict] = None
    glb_data: Optional[Dict[str, any]] = None

@dataclass
class ComplexArea:
    """Represents a Complex (Area)"""
    complex_id: str
    coordinates: Tuple[float, float]
    geometry: Optional[Dict] = None
    glb_data: Optional[Dict[str, any]] = None

class EnhancedDataLoader:
    """Enhanced data loader for VHE, PAND, Bouwblok, and Complex data with 3D support"""
    
    def __init__(self, data_dir: str = "sample_data"):
        self.data_dir = Path(data_dir)
        self.vhe_units: Dict[str, VHEUnit] = {}
        self.pand_buildings: Dict[str, PANDBuilding] = {}
        self.bouwblok_blocks: Dict[str, BouwblokBlock] = {}
        self.complex_areas: Dict[str, ComplexArea] = {}
        self.glb_files: Dict[str, str] = {}  # VHE_ID -> GLB file path
        self.loaded = False
        
    def load_all_data(self) -> bool:
        """Load all data files and establish relationships"""
        try:
            logger.info("Loading enhanced GIS data...")
            
            # Load GLB files mapping
            self._load_glb_files()
            
            # Load data files
            self._load_complex_data()
            self._load_bouwblok_data()
            self._load_pand_data()
            self._load_vhe_data()
            
            # Establish relationships
            self._establish_relationships()
            
            self.loaded = True
            logger.info(f"✅ Loaded {len(self.vhe_units)} VHE units, {len(self.pand_buildings)} PAND buildings, "
                       f"{len(self.bouwblok_blocks)} Bouwblok blocks, {len(self.complex_areas)} Complex areas")
            return True
            
        except Exception as e:
            logger.error(f"❌ Error loading data: {e}")
            return False
    
    def _load_glb_files(self):
        """Load GLB files mapping"""
        glb_dir = self.data_dir / "GLB"
        if glb_dir.exists():
            for glb_file in glb_dir.glob("*.glb"):
                # Extract VHE ID from filename (e.g., 1132_13200014.glb -> 13200014)
                vhe_id = glb_file.stem.split("_")[-1]
                self.glb_files[vhe_id] = str(glb_file)
            logger.info(f"Found {len(self.glb_files)} GLB files")
    
    def _load_complex_data(self):
        """Load complex data"""
        complex_files = list(self.data_dir.glob("GS_*_complex*.json"))
        for file_path in complex_files:
            try:
                with open(file_path, 'r', encoding='utf-8-sig') as f:
                    data = json.load(f)
                
                for feature in data.get('features', []):
                    props = feature.get('properties', {})
                    complex_id = props.get('Complex', '')
                    
                    if complex_id:
                        self.complex_areas[complex_id] = ComplexArea(
                            complex_id=complex_id,
                            coordinates=(
                                float(props.get('SHP_lat', 0)),
                                float(props.get('SHP_long', 0))
                            ),
                            geometry=feature.get('geometry'),
                            glb_data=self._extract_glb_data(props)
                        )
                        
            except Exception as e:
                logger.error(f"Error loading complex data from {file_path}: {e}")
    
    def _load_bouwblok_data(self):
        """Load bouwblok data"""
        bouwblok_files = list(self.data_dir.glob("GS_*_bouwblok*.json"))
        for file_path in bouwblok_files:
            try:
                with open(file_path, 'r', encoding='utf-8-sig') as f:
                    data = json.load(f)
                
                for feature in data.get('features', []):
                    props = feature.get('properties', {})
                    bouwblok_id = props.get('Bouwblok', '')
                    
                    if bouwblok_id:
                        self.bouwblok_blocks[bouwblok_id] = BouwblokBlock(
                            bouwblok_id=bouwblok_id,
                            complex=props.get('Complex', ''),
                            coordinates=(
                                float(props.get('SHP_lat', 0)),
                                float(props.get('SHP_long', 0))
                            ),
                            geometry=feature.get('geometry'),
                            glb_data=self._extract_glb_data(props)
                        )
                        
            except Exception as e:
                logger.error(f"Error loading bouwblok data from {file_path}: {e}")
    
    def _load_pand_data(self):
        """Load PAND data"""
        pand_files = list(self.data_dir.glob("GS_*_pand*.json"))
        for file_path in pand_files:
            try:
                with open(file_path, 'r', encoding='utf-8-sig') as f:
                    data = json.load(f)
                
                for feature in data.get('features', []):
                    props = feature.get('properties', {})
                    pand_id = props.get('PAND_ID', '')
                    
                    if pand_id:
                        self.pand_buildings[pand_id] = PANDBuilding(
                            pand_id=pand_id,
                            vbo_ids=[],  # Will be populated from VHE data
                            bouwblok=props.get('Bouwblok', ''),
                            complex=props.get('Complex', ''),
                            coordinates=(
                                float(props.get('SHP_lat', 0)),
                                float(props.get('SHP_long', 0))
                            ),
                            geometry=feature.get('geometry'),
                            glb_data=self._extract_glb_data(props)
                        )
                        
            except Exception as e:
                logger.error(f"Error loading PAND data from {file_path}: {e}")
    
    def _load_vhe_data(self):
        """Load VHE data"""
        vhe_files = list(self.data_dir.glob("GS_*_vhe*.json"))
        for file_path in vhe_files:
            try:
                with open(file_path, 'r', encoding='utf-8-sig') as f:
                    data = json.load(f)
                
                for feature in data.get('features', []):
                    props = feature.get('properties', {})
                    vhe_id = props.get('VHE', '')
                    
                    if vhe_id:
                        # Check if GLB file exists for this VHE
                        glb_data = None
                        if vhe_id in self.glb_files:
                            glb_data = {
                                'file_path': self.glb_files[vhe_id],
                                'lat': float(props.get('GLB_lat', 0)),
                                'long': float(props.get('GLB_long', 0)),
                                'scale': float(props.get('GLB_scale', 1)),
                                'displ_x': float(props.get('GLB_displ_x', 0)),
                                'displ_y': float(props.get('GLB_displ_y', 0)),
                                'displ_z': float(props.get('GLB_displ_z', 0))
                            }
                        
                        self.vhe_units[vhe_id] = VHEUnit(
                            vhe_id=vhe_id,
                            vbo_id=props.get('VBO_ID', ''),
                            pand_id=props.get('PAND_ID', ''),
                            bouwblok=props.get('Bouwblok', ''),
                            complex=props.get('Complex', ''),
                            address={
                                'straatnaam': props.get('Straatnaam', ''),
                                'huisnummer': props.get('Huisnummer', ''),
                                'postcode': props.get('Postcode', ''),
                                'woonplaats': props.get('Woonplaats', '')
                            },
                            coordinates=(
                                float(props.get('SHP_lat', 0)),
                                float(props.get('SHP_long', 0))
                            ),
                            geometry=feature.get('geometry'),
                            glb_data=glb_data
                        )
                        
            except Exception as e:
                logger.error(f"Error loading VHE data from {file_path}: {e}")
    
    def _extract_glb_data(self, props: Dict) -> Optional[Dict]:
        """Extract GLB data from properties"""
        glb_name = props.get('GLB_name')
        if glb_name and glb_name != '' and glb_name != 'null':
            return {
                'file_path': str(self.data_dir / glb_name),
                'lat': float(props.get('GLB_lat', 0)),
                'long': float(props.get('GLB_long', 0)),
                'scale': float(props.get('GLB_scale', 1)),
                'displ_x': float(props.get('GLB_displ_x', 0)),
                'displ_y': float(props.get('GLB_displ_y', 0)),
                'displ_z': float(props.get('GLB_displ_z', 0))
            }
        return None
    
    def _establish_relationships(self):
        """Establish relationships between entities"""
        # Populate VBO IDs in PAND buildings
        for vhe in self.vhe_units.values():
            if vhe.pand_id in self.pand_buildings:
                if vhe.vbo_id not in self.pand_buildings[vhe.pand_id].vbo_ids:
                    self.pand_buildings[vhe.pand_id].vbo_ids.append(vhe.vbo_id)
        
        logger.info("Relationships established")
    
    def get_vhe_by_id(self, vhe_id: str) -> Optional[VHEUnit]:
        """Get VHE unit by ID"""
        return self.vhe_units.get(vhe_id)
    
    def get_pand_by_id(self, pand_id: str) -> Optional[PANDBuilding]:
        """Get PAND building by ID"""
        return self.pand_buildings.get(pand_id)
    
    def get_bouwblok_by_id(self, bouwblok_id: str) -> Optional[BouwblokBlock]:
        """Get Bouwblok block by ID"""
        return self.bouwblok_blocks.get(bouwblok_id)
    
    def get_complex_by_id(self, complex_id: str) -> Optional[ComplexArea]:
        """Get Complex area by ID"""
        return self.complex_areas.get(complex_id)
    
    def get_vhes_by_pand(self, pand_id: str) -> List[VHEUnit]:
        """Get all VHE units in a PAND building"""
        return [vhe for vhe in self.vhe_units.values() if vhe.pand_id == pand_id]
    
    def get_vhes_by_bouwblok(self, bouwblok_id: str) -> List[VHEUnit]:
        """Get all VHE units in a Bouwblok block"""
        return [vhe for vhe in self.vhe_units.values() if vhe.bouwblok == bouwblok_id]
    
    def get_vhes_by_complex(self, complex_id: str) -> List[VHEUnit]:
        """Get all VHE units in a Complex area"""
        return [vhe for vhe in self.vhe_units.values() if vhe.complex == complex_id]
    
    def get_vhes_with_3d_models(self) -> List[VHEUnit]:
        """Get all VHE units that have 3D GLB models"""
        return [vhe for vhe in self.vhe_units.values() if vhe.glb_data is not None]
    
    def get_geojson_for_vhes(self, vhe_ids: List[str] = None) -> Dict:
        """Get GeoJSON for VHE units"""
        features = []
        
        vhes_to_process = []
        if vhe_ids:
            vhes_to_process = [self.vhe_units.get(vhe_id) for vhe_id in vhe_ids if vhe_id in self.vhe_units]
        else:
            vhes_to_process = list(self.vhe_units.values())
        
        for vhe in vhes_to_process:
            if vhe:
                feature = {
                    "type": "Feature",
                    "geometry": {
                        "type": "Point",
                        "coordinates": [vhe.coordinates[1], vhe.coordinates[0]]  # GeoJSON format: [long, lat]
                    },
                    "properties": {
                        "vhe_id": vhe.vhe_id,
                        "vbo_id": vhe.vbo_id,
                        "pand_id": vhe.pand_id,
                        "bouwblok": vhe.bouwblok,
                        "complex": vhe.complex,
                        "address": f"{vhe.address['straatnaam']} {vhe.address['huisnummer']}, {vhe.address['postcode']} {vhe.address['woonplaats']}",
                        "straatnaam": vhe.address['straatnaam'],
                        "huisnummer": vhe.address['huisnummer'],
                        "postcode": vhe.address['postcode'],
                        "woonplaats": vhe.address['woonplaats'],
                        "has_3d_model": vhe.glb_data is not None,
                        "glb_data": vhe.glb_data
                    }
                }
                features.append(feature)
        
        return {
            "type": "FeatureCollection",
            "features": features
        }
    
    def get_geojson_for_pands(self, pand_ids: List[str] = None) -> Dict:
        """Get GeoJSON for PAND buildings"""
        features = []
        
        pands_to_process = []
        if pand_ids:
            pands_to_process = [self.pand_buildings.get(pand_id) for pand_id in pand_ids if pand_id in self.pand_buildings]
        else:
            pands_to_process = list(self.pand_buildings.values())
        
        for pand in pands_to_process:
            if pand and pand.geometry:
                feature = {
                    "type": "Feature",
                    "geometry": pand.geometry,
                    "properties": {
                        "pand_id": pand.pand_id,
                        "bouwblok": pand.bouwblok,
                        "complex": pand.complex,
                        "vbo_count": len(pand.vbo_ids),
                        "vbo_ids": pand.vbo_ids,
                        "has_3d_model": pand.glb_data is not None,
                        "glb_data": pand.glb_data
                    }
                }
                features.append(feature)
        
        return {
            "type": "FeatureCollection",
            "features": features
        }
    
    def get_3d_models_data(self) -> Dict:
        """Get data for 3D models"""
        models_data = {
            "vhe_models": [],
            "pand_models": [],
            "bouwblok_models": [],
            "complex_models": []
        }
        
        # VHE models
        for vhe in self.get_vhes_with_3d_models():
            models_data["vhe_models"].append({
                "id": vhe.vhe_id,
                "type": "vhe",
                "address": f"{vhe.address['straatnaam']} {vhe.address['huisnummer']}",
                "coordinates": vhe.coordinates,
                "glb_data": vhe.glb_data
            })
        
        # PAND models
        for pand in self.pand_buildings.values():
            if pand.glb_data:
                models_data["pand_models"].append({
                    "id": pand.pand_id,
                    "type": "pand",
                    "bouwblok": pand.bouwblok,
                    "coordinates": pand.coordinates,
                    "glb_data": pand.glb_data
                })
        
        # Bouwblok models
        for bouwblok in self.bouwblok_blocks.values():
            if bouwblok.glb_data:
                models_data["bouwblok_models"].append({
                    "id": bouwblok.bouwblok_id,
                    "type": "bouwblok",
                    "complex": bouwblok.complex,
                    "coordinates": bouwblok.coordinates,
                    "glb_data": bouwblok.glb_data
                })
        
        # Complex models
        for complex_area in self.complex_areas.values():
            if complex_area.glb_data:
                models_data["complex_models"].append({
                    "id": complex_area.complex_id,
                    "type": "complex",
                    "coordinates": complex_area.coordinates,
                    "glb_data": complex_area.glb_data
                })
        
        return models_data

# Global instance
enhanced_data_loader = EnhancedDataLoader()
