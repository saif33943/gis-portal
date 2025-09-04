#!/usr/bin/env python3
"""
Professional IFC to Web Converter
Converts IFC files to web-optimized JSON with proper materials support
"""

import os
import json
import logging
import ifcopenshell
import ifcopenshell.util.element
import ifcopenshell.util.placement
import ifcopenshell.util.shape
from pathlib import Path
from typing import Dict, List, Optional, Any, Tuple
from datetime import datetime

logger = logging.getLogger(__name__)

class ProfessionalIFCtoWebConverter:
    def __init__(self):
        """Initialize the professional IFC to web converter"""
        self.output_dir = Path("web_models")
        self.output_dir.mkdir(exist_ok=True)
        
        # Material color mapping for web visualization
        self.material_colors = {
            "Concrete": [0.8, 0.8, 0.8],
            "Steel": [0.7, 0.7, 0.7],
            "Glass": [0.9, 0.95, 1.0],
            "Wood": [0.6, 0.4, 0.2],
            "Gypsum": [0.95, 0.95, 0.95],
            "Aluminum": [0.8, 0.8, 0.9],
            "Copper": [0.8, 0.5, 0.2],
            "Plastic": [0.9, 0.9, 0.9],
            "Default": [0.7, 0.7, 0.7]
        }

    def convert_ifc_to_web(self, ifc_file_path: str) -> Optional[str]:
        """Convert IFC file to web-optimized JSON with materials"""
        logger.info(f"Starting professional IFC to web conversion: {ifc_file_path}")
        
        ifc_path = Path(ifc_file_path)
        if not ifc_path.exists():
            logger.error(f"IFC file not found: {ifc_file_path}")
            return None
            
        try:
            # Step 1: Load IFC file
            ifc_model = self._load_ifc_file(ifc_path)
            if not ifc_model:
                logger.error("Failed to load IFC file")
                return None
                
            # Step 2: Extract materials
            materials = self._extract_materials(ifc_model)
            
            # Step 3: Extract building elements with materials
            elements = self._extract_building_elements(ifc_model, materials)
            
            # Step 4: Create web-optimized structure
            web_data = self._create_web_structure(ifc_model, elements, materials)
            
            # Step 5: Save web file
            output_file = self._save_web_file(web_data, ifc_path.stem)
            
            logger.info(f"Professional IFC to web conversion completed: {output_file}")
            return output_file
            
        except Exception as e:
            logger.error(f"Error in IFC to web conversion: {e}")
            return None

    def _load_ifc_file(self, ifc_path: Path) -> Optional[Any]:
        """Load IFC file using IfcOpenShell"""
        try:
            logger.info(f"Loading IFC file: {ifc_path}")
            ifc_model = ifcopenshell.open(str(ifc_path))
            logger.info(f"IFC file loaded successfully with {len(ifc_model)} entities")
            return ifc_model
        except Exception as e:
            logger.error(f"Error loading IFC file: {e}")
            return None

    def _extract_materials(self, ifc_model: Any) -> Dict[str, Dict[str, Any]]:
        """Extract materials from IFC model"""
        logger.info("Extracting materials from IFC model...")
        
        materials = {}
        
        for entity in ifc_model:
            if entity.is_a("IfcMaterial"):
                material_id = entity.GlobalId
                material_name = getattr(entity, "Name", "Unknown Material")
                material_desc = getattr(entity, "Description", "")
                
                # Get material color based on name
                color = self._get_material_color(material_name)
                
                materials[material_id] = {
                    "id": material_id,
                    "name": material_name,
                    "description": material_desc,
                    "color": color,
                    "transparency": 0.0,
                    "reflectance": 0.5,
                    "properties": {}
                }
                
                # Extract material properties
                if hasattr(entity, "HasProperties"):
                    for prop in entity.HasProperties:
                        if hasattr(prop, "Name") and hasattr(prop, "NominalValue"):
                            materials[material_id]["properties"][prop.Name] = str(prop.NominalValue)
        
        logger.info(f"Extracted {len(materials)} materials")
        return materials

    def _get_material_color(self, material_name: str) -> List[float]:
        """Get color for material based on name"""
        material_name_lower = material_name.lower()
        
        for key, color in self.material_colors.items():
            if key.lower() in material_name_lower:
                return color
        
        return self.material_colors["Default"]

    def _extract_building_elements(self, ifc_model: Any, materials: Dict[str, Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Extract building elements with material assignments"""
        logger.info("Extracting building elements...")
        
        elements = []
        element_types = [
            "IfcWall", "IfcWindow", "IfcDoor", "IfcSlab", "IfcColumn", 
            "IfcBeam", "IfcDuctSegment", "IfcPipeSegment", "IfcStair",
            "IfcRoof", "IfcCeiling", "IfcFurnishingElement"
        ]
        
        for entity in ifc_model:
            if entity.is_a() in element_types:
                element_data = self._extract_element_data(entity, materials)
                if element_data:
                    elements.append(element_data)
        
        logger.info(f"Extracted {len(elements)} building elements")
        return elements

    def _extract_element_data(self, entity: Any, materials: Dict[str, Dict[str, Any]]) -> Optional[Dict[str, Any]]:
        """Extract data from a single building element"""
        try:
            # Basic element information
            element_data = {
                "id": entity.GlobalId,
                "type": entity.is_a(),
                "name": getattr(entity, "Name", "Unnamed Element"),
                "description": getattr(entity, "Description", ""),
                "material_id": None,
                "material_name": "Default",
                "color": self.material_colors["Default"],
                "position": [0, 0, 0],
                "dimensions": [1, 1, 1],
                "properties": {},
                "geometry": {
                    "type": "extrusion",
                    "vertices": [],
                    "faces": []
                }
            }
            
            # Extract material assignment
            material_info = self._get_element_material(entity, materials)
            if material_info:
                element_data["material_id"] = material_info["id"]
                element_data["material_name"] = material_info["name"]
                element_data["color"] = material_info["color"]
            
            # Extract placement and geometry
            placement_info = self._extract_element_placement(entity)
            if placement_info:
                element_data["position"] = placement_info["position"]
                element_data["dimensions"] = placement_info["dimensions"]
            
            # Extract element properties
            element_data["properties"] = self._extract_element_properties(entity)
            
            # Extract geometry
            geometry_info = self._extract_element_geometry(entity)
            if geometry_info:
                element_data["geometry"] = geometry_info
            
            return element_data
            
        except Exception as e:
            logger.error(f"Error extracting element data: {e}")
            return None

    def _get_element_material(self, entity: Any, materials: Dict[str, Dict[str, Any]]) -> Optional[Dict[str, Any]]:
        """Get material assignment for an element"""
        try:
            if hasattr(entity, "HasAssociations"):
                for association in entity.HasAssociations:
                    if association.is_a("IfcRelAssociatesMaterial"):
                        material = association.RelatingMaterial
                        if hasattr(material, "GlobalId"):
                            material_id = material.GlobalId
                            if material_id in materials:
                                return materials[material_id]
            
            return None
            
        except Exception as e:
            logger.error(f"Error getting element material: {e}")
            return None

    def _extract_element_placement(self, entity: Any) -> Optional[Dict[str, Any]]:
        """Extract placement information from element"""
        try:
            if hasattr(entity, "ObjectPlacement"):
                placement = entity.ObjectPlacement
                
                # Get position from placement
                position = [0, 0, 0]
                dimensions = [1, 1, 1]
                
                if hasattr(placement, "RelativePlacement"):
                    relative_placement = placement.RelativePlacement
                    if hasattr(relative_placement, "Location"):
                        location = relative_placement.Location
                        if hasattr(location, "Coordinates"):
                            coords = location.Coordinates
                            if len(coords) >= 3:
                                position = [float(coords[0]), float(coords[1]), float(coords[2])]
                
                return {
                    "position": position,
                    "dimensions": dimensions
                }
            
            return None
            
        except Exception as e:
            logger.error(f"Error extracting element placement: {e}")
            return None

    def _extract_element_properties(self, entity: Any) -> Dict[str, Any]:
        """Extract properties from element"""
        properties = {}
        
        try:
            # Extract basic properties
            for attr in ["ObjectType", "Tag", "ElementType"]:
                if hasattr(entity, attr):
                    value = getattr(entity, attr)
                    if value:
                        properties[attr] = str(value)
            
            # Extract Pset properties
            if hasattr(entity, "IsDefinedBy"):
                for definition in entity.IsDefinedBy:
                    if definition.is_a("IfcRelDefinesByProperties"):
                        property_set = definition.RelatingPropertyDefinition
                        if property_set.is_a("IfcPropertySet"):
                            for prop in property_set.HasProperties:
                                if hasattr(prop, "Name") and hasattr(prop, "NominalValue"):
                                    properties[prop.Name] = str(prop.NominalValue)
            
            return properties
            
        except Exception as e:
            logger.error(f"Error extracting element properties: {e}")
            return properties

    def _extract_element_geometry(self, entity: Any) -> Optional[Dict[str, Any]]:
        """Extract geometry from element"""
        try:
            if hasattr(entity, "Representation"):
                representation = entity.Representation
                if hasattr(representation, "Representations"):
                    for rep in representation.Representations:
                        if rep.RepresentationIdentifier == "Body":
                            return self._extract_geometry_from_representation(rep)
            
            return None
            
        except Exception as e:
            logger.error(f"Error extracting element geometry: {e}")
            return None

    def _extract_geometry_from_representation(self, representation: Any) -> Dict[str, Any]:
        """Extract geometry from representation"""
        try:
            geometry_data = {
                "type": "extrusion",
                "vertices": [],
                "faces": []
            }
            
            # For now, create simple box geometry
            # In a full implementation, this would extract actual geometry from IFC
            vertices = [
                [0, 0, 0], [1, 0, 0], [1, 1, 0], [0, 1, 0],
                [0, 0, 1], [1, 0, 1], [1, 1, 1], [0, 1, 1]
            ]
            
            faces = [
                [0, 1, 2, 3],  # bottom
                [4, 5, 6, 7],  # top
                [0, 1, 5, 4],  # front
                [2, 3, 7, 6],  # back
                [1, 2, 6, 5],  # right
                [0, 3, 7, 4]   # left
            ]
            
            geometry_data["vertices"] = vertices
            geometry_data["faces"] = faces
            
            return geometry_data
            
        except Exception as e:
            logger.error(f"Error extracting geometry from representation: {e}")
            return {
                "type": "extrusion",
                "vertices": [],
                "faces": []
            }

    def _create_web_structure(self, ifc_model: Any, elements: List[Dict[str, Any]], materials: Dict[str, Dict[str, Any]]) -> Dict[str, Any]:
        """Create web-optimized structure from IFC data"""
        logger.info("Creating web-optimized structure...")
        
        # Group elements by category
        categorized_elements = {}
        for element in elements:
            category = element["type"].replace("Ifc", "")
            if category not in categorized_elements:
                categorized_elements[category] = []
            categorized_elements[category].append(element)
        
        # Create material summary
        material_summary = {}
        for material_id, material_data in materials.items():
            material_summary[material_id] = {
                "name": material_data["name"],
                "color": material_data["color"],
                "transparency": material_data["transparency"]
            }
        
        web_data = {
            "metadata": {
                "format": "professional-ifc-web",
                "version": "2.0",
                "conversion_date": datetime.now().isoformat(),
                "source": "ifc_file",
                "total_elements": len(elements),
                "total_materials": len(materials),
                "categories": list(categorized_elements.keys())
            },
            "materials": material_summary,
            "revit_elements": categorized_elements,
            "viewer_config": {
                "camera": {
                    "position": [50, 50, 50],
                    "target": [0, 0, 0],
                    "fov": 60
                },
                "lighting": {
                    "ambient": [0.3, 0.3, 0.3],
                    "directional": [0.7, 0.7, 0.7]
                },
                "controls": {
                    "enable_rotation": True,
                    "enable_zoom": True,
                    "enable_pan": True
                },
                "element_visibility": {
                    "show_walls": True,
                    "show_windows": True,
                    "show_doors": True,
                    "show_floors": True,
                    "show_structural": True,
                    "show_mep": True
                },
                "category_colors": self._create_category_colors(categorized_elements)
            }
        }
        
        return web_data

    def _create_category_colors(self, categorized_elements: Dict[str, List[Dict[str, Any]]]) -> Dict[str, List[float]]:
        """Create color mapping for categories"""
        category_colors = {}
        
        # Define colors for common categories
        color_mapping = {
            "Wall": [0.8, 0.8, 0.8],
            "Window": [0.7, 0.9, 1.0],
            "Door": [0.8, 0.6, 0.4],
            "Slab": [0.7, 0.7, 0.7],
            "Column": [0.5, 0.5, 0.5],
            "Beam": [0.4, 0.4, 0.4],
            "DuctSegment": [0.2, 0.8, 0.2],
            "PipeSegment": [0.2, 0.2, 0.8],
            "Stair": [0.6, 0.6, 0.6],
            "Roof": [0.6, 0.6, 0.6],
            "Ceiling": [0.95, 0.95, 0.95],
            "FurnishingElement": [0.8, 0.6, 0.4]
        }
        
        for category in categorized_elements.keys():
            if category in color_mapping:
                category_colors[category] = color_mapping[category]
            else:
                category_colors[category] = [0.7, 0.7, 0.7]  # Default gray
        
        return category_colors

    def _save_web_file(self, web_data: Dict[str, Any], base_name: str) -> str:
        """Save web-optimized data to JSON file"""
        try:
            output_file = self.output_dir / f"{base_name}_professional_web.json"
            
            with open(output_file, 'w') as f:
                json.dump(web_data, f, indent=2)
            
            logger.info(f"Web file saved: {output_file}")
            return str(output_file)
            
        except Exception as e:
            logger.error(f"Error saving web file: {e}")
            return None

def main():
    """Main function to run professional IFC to web conversion"""
    print("Professional IFC to Web Converter")
    print("=" * 50)
    
    converter = ProfessionalIFCtoWebConverter()
    
    # Convert the professional IFC file
    ifc_file = "converted_models/1132_working.ifc"
    
    if os.path.exists(ifc_file):
        output_file = converter.convert_ifc_to_web(ifc_file)
        
        if output_file:
            print(f"Professional IFC to web conversion completed!")
            print(f"Output file: {output_file}")
            print(f"Materials preserved from IFC")
            print(f"Building elements with proper categorization")
            print(f"Web-optimized format ready for 3D viewer")
        else:
            print("Conversion failed")
    else:
        print(f"IFC file not found: {ifc_file}")
        print("Run the RVT to IFC converter first")

if __name__ == "__main__":
    main()
