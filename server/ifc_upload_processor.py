#!/usr/bin/env python3
"""
IFC Upload Processor
Handles direct IFC file uploads and converts them to web-optimized format
"""

import os
import json
import logging
import shutil
from pathlib import Path
from typing import Dict, Optional, List, Any
from datetime import datetime
import ifcopenshell
import ifcopenshell.util.element
import ifcopenshell.util.placement
import ifcopenshell.util.shape
import psycopg2
from psycopg2.extras import RealDictCursor

logger = logging.getLogger(__name__)

class IFCUploadProcessor:
    def __init__(self, database_url: str = None):
        """Initialize IFC upload processor"""
        self.database_url = database_url or os.getenv("DATABASE_URL", "postgresql://gis:gis@localhost:5432/gis")
        
        # Directory paths
        self.upload_dir = Path("uploads/ifc")
        self.web_models_dir = Path("web_models")
        self.processed_models_dir = Path("processed_models")
        
        # Ensure directories exist
        self.upload_dir.mkdir(parents=True, exist_ok=True)
        self.web_models_dir.mkdir(exist_ok=True)
        self.processed_models_dir.mkdir(exist_ok=True)
    
    def process_ifc_upload(self, uploaded_file_path: str, model_name: str = None, 
                          building_name: str = None, description: str = None) -> Dict[str, Any]:
        """Process uploaded IFC file and convert to web format"""
        logger.info(f"Processing IFC upload: {uploaded_file_path}")
        
        try:
            # Step 1: Validate IFC file
            ifc_path = Path(uploaded_file_path)
            if not self._validate_ifc_file(ifc_path):
                raise ValueError("Invalid IFC file")
            
            # Step 2: Extract model information
            model_info = self._extract_model_info(ifc_path)
            
            # Step 3: Convert to web-optimized format
            web_model_path = self._convert_to_web_format(ifc_path, model_info)
            
            # Step 4: Register in database
            model_id = self._register_model_in_database(ifc_path, web_model_path, model_info, 
                                                       model_name, building_name, description)
            
            # Step 5: Create viewer configuration
            viewer_config = self._create_viewer_config(model_info, web_model_path)
            
            logger.info(f"IFC upload processing completed successfully: {model_id}")
            
            return {
                "success": True,
                "model_id": model_id,
                "model_name": model_name or model_info.get("model_name", "Uploaded Model"),
                "building_name": building_name or model_info.get("building_name", "Unknown Building"),
                "web_model_path": str(web_model_path),
                "total_elements": model_info.get("total_elements", 0),
                "total_floors": model_info.get("total_floors", 1),
                "dimensions": model_info.get("dimensions", {}),
                "materials": model_info.get("materials", []),
                "viewer_config": viewer_config,
                "processed_date": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error processing IFC upload: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def _validate_ifc_file(self, ifc_path: Path) -> bool:
        """Validate IFC file format"""
        try:
            if not ifc_path.exists():
                logger.error(f"IFC file not found: {ifc_path}")
                return False
            
            # Try to open with IfcOpenShell
            ifc_model = ifcopenshell.open(str(ifc_path))
            
            # Check if it has basic IFC structure by searching for required entities
            has_project = False
            has_building = False
            entity_count = 0
            
            # Search through all entities until we find both required ones
            for entity in ifc_model:
                entity_count += 1
                if entity.is_a("IfcProject"):
                    has_project = True
                    logger.info(f"Found IfcProject at entity {entity_count}")
                elif entity.is_a("IfcBuilding"):
                    has_building = True
                    logger.info(f"Found IfcBuilding at entity {entity_count}")
                
                # Check if we found both required entities
                if has_project and has_building:
                    break
            
            if entity_count == 0:
                logger.error("IFC file is empty")
                return False
            
            if not has_project or not has_building:
                logger.error("IFC file missing required Project or Building entities")
                return False
            
            logger.info(f"IFC file validated successfully: {entity_count} entities scanned")
            return True
            
        except Exception as e:
            logger.error(f"IFC file validation failed: {e}")
            return False
    
    def _extract_model_info(self, ifc_path: Path) -> Dict[str, Any]:
        """Extract comprehensive model information from IFC file"""
        try:
            ifc_model = ifcopenshell.open(str(ifc_path))
            
            # Extract basic information
            model_info = {
                "model_name": ifc_path.stem,
                "building_name": "Unknown Building",
                "total_elements": 0,
                "total_floors": 0,
                "materials": [],
                "categories": {},
                "dimensions": {"width": 0, "depth": 0, "height": 0},
                "entities": {}
            }
            
            # Count entities by type
            for entity in ifc_model:
                entity_type = entity.is_a()
                model_info["entities"][entity_type] = model_info["entities"].get(entity_type, 0) + 1
                
                # Count building elements
                if entity.is_a("IfcBuildingElement"):
                    model_info["total_elements"] += 1
                    
                    # Categorize elements
                    category = entity_type.replace("Ifc", "")
                    model_info["categories"][category] = model_info["categories"].get(category, 0) + 1
                
                # Extract building name
                elif entity.is_a("IfcBuilding") and hasattr(entity, "Name"):
                    model_info["building_name"] = entity.Name or "Unknown Building"
                
                # Count floors
                elif entity.is_a("IfcBuildingStorey"):
                    model_info["total_floors"] += 1
            
            # Extract materials
            materials = self._extract_materials(ifc_model)
            model_info["materials"] = materials
            
            # Calculate dimensions
            dimensions = self._calculate_model_dimensions(ifc_model)
            model_info["dimensions"] = dimensions
            
            logger.info(f"Model info extracted: {model_info['total_elements']} elements, "
                       f"{model_info['total_floors']} floors, {len(materials)} materials")
            
            return model_info
            
        except Exception as e:
            logger.error(f"Error extracting model info: {e}")
            return {
                "model_name": ifc_path.stem,
                "building_name": "Unknown Building",
                "total_elements": 0,
                "total_floors": 1,
                "materials": [],
                "categories": {},
                "dimensions": {"width": 0, "depth": 0, "height": 0},
                "entities": {}
            }
    
    def _extract_materials(self, ifc_model: Any) -> List[Dict[str, Any]]:
        """Extract materials from IFC model"""
        materials = []
        material_mapping = {
            "Concrete": {"color": [0.8, 0.8, 0.8], "transparency": 0.0},
            "Steel": {"color": [0.7, 0.7, 0.7], "transparency": 0.0},
            "Glass": {"color": [0.9, 0.95, 1.0], "transparency": 0.8},
            "Wood": {"color": [0.6, 0.4, 0.2], "transparency": 0.0},
            "Gypsum": {"color": [0.95, 0.95, 0.95], "transparency": 0.0}
        }
        
        try:
            # Extract material definitions
            for entity in ifc_model:
                if entity.is_a("IfcMaterial"):
                    material_name = entity.Name or "Unknown"
                    
                    # Find matching material properties
                    material_props = material_mapping.get(material_name, 
                                                        material_mapping["Concrete"])
                    
                    materials.append({
                        "name": material_name,
                        "color": material_props["color"],
                        "transparency": material_props["transparency"]
                    })
            
            # If no materials found, add defaults
            if not materials:
                for name, props in material_mapping.items():
                    materials.append({
                        "name": name,
                        "color": props["color"],
                        "transparency": props["transparency"]
                    })
            
            return materials
            
        except Exception as e:
            logger.error(f"Error extracting materials: {e}")
            return [{"name": "Concrete", "color": [0.8, 0.8, 0.8], "transparency": 0.0}]
    
    def _calculate_model_dimensions(self, ifc_model: Any) -> Dict[str, float]:
        """Calculate model dimensions from IFC entities"""
        try:
            min_x, min_y, min_z = float('inf'), float('inf'), float('inf')
            max_x, max_y, max_z = float('-inf'), float('-inf'), float('-inf')
            
            for entity in ifc_model:
                if hasattr(entity, "ObjectPlacement"):
                    placement = entity.ObjectPlacement
                    if placement and hasattr(placement, "Location"):
                        location = placement.Location
                        if location and hasattr(location, "Coordinates"):
                            coords = location.Coordinates
                            if coords:
                                x, y, z = coords[0], coords[1], coords[2]
                                min_x = min(min_x, x)
                                min_y = min(min_y, y)
                                min_z = min(min_z, z)
                                max_x = max(max_x, x)
                                max_y = max(max_y, y)
                                max_z = max(max_z, z)
            
            if min_x == float('inf'):
                # Default dimensions if no coordinates found
                return {"width": 50, "depth": 30, "height": 20}
            
            return {
                "width": max_x - min_x,
                "depth": max_y - min_y,
                "height": max_z - min_z
            }
            
        except Exception as e:
            logger.error(f"Error calculating dimensions: {e}")
            return {"width": 50, "depth": 30, "height": 20}
    
    def _convert_to_web_format(self, ifc_path: Path, model_info: Dict[str, Any]) -> Path:
        """Convert IFC to web-optimized JSON format"""
        try:
            web_model_path = self.web_models_dir / f"{ifc_path.stem}_web.json"
            
            # Create web-optimized structure
            elements = self._extract_web_elements(ifc_path, model_info)
            
            # Organize elements by category for the viewer
            revit_elements = {}
            for element in elements:
                category = element.get("type", "Unknown")
                if category not in revit_elements:
                    revit_elements[category] = []
                revit_elements[category].append(element)
            
            web_model = {
                "metadata": {
                    "model_name": model_info["model_name"],
                    "building_name": model_info["building_name"],
                    "total_elements": model_info["total_elements"],
                    "total_floors": model_info["total_floors"],
                    "dimensions": model_info["dimensions"],
                    "materials": model_info["materials"],
                    "categories": model_info["categories"],
                    "conversion_date": datetime.now().isoformat(),
                    "source_file": str(ifc_path)
                },
                "elements": elements,  # Keep flat array for backward compatibility
                "revit_elements": revit_elements,  # Add categorized elements for viewer
                "viewer_config": {
                    "camera_position": [50, 50, 50],
                    "camera_target": [0, 0, 0],
                    "lighting": {
                        "ambient": {"color": [0.4, 0.4, 0.4], "intensity": 0.6},
                        "directional": {"color": [1, 1, 1], "intensity": 0.8, "position": [10, 10, 5]}
                    },
                    "materials": model_info["materials"],
                    "category_colors": {
                        "Wall": [0.8, 0.8, 0.8],
                        "Window": [0.9, 0.95, 1.0],
                        "Door": [0.6, 0.4, 0.2],
                        "Slab": [0.7, 0.7, 0.7],
                        "Column": [0.7, 0.7, 0.7]
                    }
                }
            }
            
            # Save web model
            with open(web_model_path, 'w', encoding='utf-8') as f:
                json.dump(web_model, f, indent=2)
            
            logger.info(f"Web model created: {web_model_path}")
            return web_model_path
            
        except Exception as e:
            logger.error(f"Error converting to web format: {e}")
            raise
    
    def _extract_web_elements(self, ifc_path: Path, model_info: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Extract elements in web-optimized format"""
        try:
            ifc_model = ifcopenshell.open(str(ifc_path))
            elements = []
            
            for entity in ifc_model:
                if entity.is_a("IfcBuildingElement"):
                    # Determine element type for geometry
                    element_type = entity.is_a().replace("Ifc", "")
                    geometry_type = self._map_element_to_geometry_type(element_type)
                    
                    # Get position and dimensions
                    position = [0, 0, 0]
                    dimensions = [1, 1, 1]
                    
                    # Try to extract position and dimensions from IFC entity
                    if hasattr(entity, "ObjectPlacement"):
                        placement = entity.ObjectPlacement
                        if placement and hasattr(placement, "Location"):
                            location = placement.Location
                            if location and hasattr(location, "Coordinates"):
                                coords = location.Coordinates
                                if coords:
                                    position = [coords[0], coords[1], coords[2]]
                    
                    # Try to get dimensions from representation
                    if hasattr(entity, "Representation"):
                        representation = entity.Representation
                        if representation and hasattr(representation, "Representations"):
                            for rep in representation.Representations:
                                if hasattr(rep, "Items"):
                                    for item in rep.Items:
                                        # Try different ways to get dimensions
                                        if hasattr(item, "XDim") and hasattr(item, "YDim") and hasattr(item, "ZDim"):
                                            dimensions = [item.XDim, item.YDim, item.ZDim]
                                            break
                                        elif hasattr(item, "Depth") and hasattr(item, "Width") and hasattr(item, "Height"):
                                            dimensions = [item.Width, item.Depth, item.Height]
                                            break
                                        elif hasattr(item, "Size"):
                                            size = item.Size
                                            if hasattr(size, "X") and hasattr(size, "Y") and hasattr(size, "Z"):
                                                dimensions = [size.X, size.Y, size.Z]
                                                break
                                        elif hasattr(item, "Profile"):
                                            profile = item.Profile
                                            if hasattr(profile, "XDim") and hasattr(profile, "YDim"):
                                                # For 2D profiles, use a default height
                                                dimensions = [profile.XDim, profile.YDim, 3.0]
                                                break
                    
                    # If still default dimensions, try to estimate based on element type
                    if dimensions == [1, 1, 1]:
                        # Estimate dimensions based on element type
                        if element_type in ["Wall", "WallStandardCase"]:
                            dimensions = [0.3, 5.0, 3.0]  # Thickness, length, height
                        elif element_type in ["Slab", "Roof"]:
                            dimensions = [5.0, 5.0, 0.3]  # Length, width, thickness
                        elif element_type in ["Column", "Beam", "Member"]:
                            dimensions = [0.3, 0.3, 3.0]  # Width, depth, height
                        elif element_type in ["Window", "Door"]:
                            dimensions = [1.2, 0.1, 2.1]  # Width, thickness, height
                        elif element_type == "CurtainWall":
                            dimensions = [3.0, 0.1, 3.0]  # Width, thickness, height
                        else:
                            dimensions = [2.0, 2.0, 2.0]  # Default reasonable size
                    
                    # Get material color based on element type
                    material_color = self._get_material_color(element_type)
                    
                    element = {
                        "id": str(entity.id()),
                        "type": element_type,
                        "name": getattr(entity, "Name", f"Element_{entity.id()}"),
                        "position": position,
                        "dimensions": dimensions,
                        "color": material_color,
                        "material": self._get_material_name(element_type),
                        "floor_level": 0,  # Default floor
                        "geometry": {
                            "type": geometry_type,
                            "dimensions": dimensions
                        },
                        "properties": {
                            "category": element_type,
                            "material": self._get_material_name(element_type),
                            "floor_level": 0
                        }
                    }
                    
                    elements.append(element)
            
            return elements
            
        except Exception as e:
            logger.error(f"Error extracting web elements: {e}")
            return []
    
    def _map_element_to_geometry_type(self, element_type: str) -> str:
        """Map IFC element type to geometry type for 3D viewer"""
        geometry_mapping = {
            "Wall": "extrusion",
            "WallStandardCase": "extrusion", 
            "Slab": "extrusion",
            "Column": "extrusion",
            "Beam": "extrusion",
            "Member": "extrusion",
            "Window": "opening",
            "Door": "opening",
            "CurtainWall": "extrusion",
            "Roof": "extrusion",
            "Stair": "extrusion",
            "Railing": "extrusion",
            "FurnishingElement": "family",
            "SanitaryTerminal": "family",
            "DistributionElement": "family",
            "BuildingElementProxy": "extrusion"
        }
        return geometry_mapping.get(element_type, "extrusion")
    
    def _get_material_color(self, element_type: str) -> List[float]:
        """Get material color based on element type"""
        color_mapping = {
            "Wall": [0.8, 0.8, 0.8],
            "WallStandardCase": [0.8, 0.8, 0.8],
            "Slab": [0.7, 0.7, 0.7],
            "Column": [0.7, 0.7, 0.7],
            "Beam": [0.7, 0.7, 0.7],
            "Member": [0.7, 0.7, 0.7],
            "Window": [0.9, 0.95, 1.0],
            "Door": [0.6, 0.4, 0.2],
            "CurtainWall": [0.9, 0.95, 1.0],
            "Roof": [0.6, 0.6, 0.6],
            "Stair": [0.8, 0.8, 0.8],
            "Railing": [0.7, 0.7, 0.7],
            "FurnishingElement": [0.9, 0.9, 0.9],
            "SanitaryTerminal": [0.9, 0.9, 0.9],
            "DistributionElement": [0.8, 0.8, 0.8],
            "BuildingElementProxy": [0.8, 0.8, 0.8]
        }
        return color_mapping.get(element_type, [0.8, 0.8, 0.8])
    
    def _get_material_name(self, element_type: str) -> str:
        """Get material name based on element type"""
        material_mapping = {
            "Wall": "Concrete",
            "WallStandardCase": "Concrete",
            "Slab": "Concrete", 
            "Column": "Concrete",
            "Beam": "Steel",
            "Member": "Steel",
            "Window": "Glass",
            "Door": "Wood",
            "CurtainWall": "Glass",
            "Roof": "Concrete",
            "Stair": "Concrete",
            "Railing": "Steel",
            "FurnishingElement": "Plastic",
            "SanitaryTerminal": "Ceramic",
            "DistributionElement": "Metal",
            "BuildingElementProxy": "Concrete"
        }
        return material_mapping.get(element_type, "Concrete")
    
    def _register_model_in_database(self, ifc_path: Path, web_model_path: Path, 
                                   model_info: Dict[str, Any], model_name: str = None,
                                   building_name: str = None, description: str = None) -> str:
        """Register the processed model in the database"""
        try:
            model_id = f"uploaded_{ifc_path.stem}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            
            with psycopg2.connect(self.database_url, cursor_factory=RealDictCursor) as conn:
                with conn.cursor() as cur:
                    cur.execute("""
                        INSERT INTO bim_models (
                            model_id, model_name, building_name, ifc_file_path,
                            web_model_path, total_floors, metadata, conversion_status,
                            file_size_bytes, created_date, last_updated
                        ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    """, (
                        model_id,
                        model_name or model_info["model_name"],
                        building_name or model_info["building_name"],
                        str(ifc_path),
                        str(web_model_path),
                        model_info["total_floors"],
                        json.dumps({
                            "total_elements": model_info["total_elements"],
                            "dimensions": model_info["dimensions"],
                            "materials": model_info["materials"],
                            "categories": model_info["categories"],
                            "description": description or f"Uploaded IFC model: {ifc_path.name}"
                        }),
                        "completed",
                        ifc_path.stat().st_size,
                        datetime.now(),
                        datetime.now()
                    ))
                    
                    conn.commit()
            
            logger.info(f"Model registered in database: {model_id}")
            return model_id
            
        except Exception as e:
            logger.error(f"Error registering model in database: {e}")
            raise
    
    def _create_viewer_config(self, model_info: Dict[str, Any], web_model_path: Path) -> Dict[str, Any]:
        """Create viewer configuration for the model"""
        return {
            "model_path": str(web_model_path),
            "camera": {
                "position": [50, 50, 50],
                "target": [0, 0, 0],
                "fov": 75
            },
            "lighting": {
                "ambient": {"color": [0.4, 0.4, 0.4], "intensity": 0.6},
                "directional": {"color": [1, 1, 1], "intensity": 0.8, "position": [10, 10, 5]}
            },
            "materials": model_info["materials"],
            "category_colors": {
                "Wall": [0.8, 0.8, 0.8],
                "Window": [0.9, 0.95, 1.0],
                "Door": [0.6, 0.4, 0.2],
                "Slab": [0.7, 0.7, 0.7],
                "Column": [0.7, 0.7, 0.7]
            },
            "controls": {
                "enable_rotation": True,
                "enable_zoom": True,
                "enable_pan": True,
                "auto_rotate": False
            }
        }

# Global instance
ifc_upload_processor = IFCUploadProcessor()
