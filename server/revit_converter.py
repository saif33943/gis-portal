#!/usr/bin/env python3
"""
Revit to glTF Converter
Converts Revit (.rvt) files to glTF format for web 3D visualization
"""

import os
import json
import subprocess
import logging
from typing import Dict, Optional, List
from pathlib import Path

logger = logging.getLogger(__name__)

class RevitConverter:
    def __init__(self, input_dir: str = "bim_models", output_dir: str = "converted_models"):
        """Initialize Revit converter"""
        self.input_dir = input_dir
        self.output_dir = output_dir
        self.supported_formats = ['.rvt', '.ifc']
        
        # Create output directory
        os.makedirs(output_dir, exist_ok=True)
        
        # Conversion status tracking
        self.conversion_status = {}
    
    def convert_revit_to_gltf(self, revit_file: str, complex_id: str) -> Dict:
        """Convert Revit file to glTF format"""
        try:
            revit_path = os.path.join(self.input_dir, revit_file)
            output_name = f"{complex_id}_model.glb"
            output_path = os.path.join(self.output_dir, output_name)
            
            if not os.path.exists(revit_path):
                raise FileNotFoundError(f"Revit file not found: {revit_path}")
            
            logger.info(f"🔄 Converting {revit_file} to glTF...")
            
            # Method 1: Try using FreeCAD (if available)
            if self._try_freecad_conversion(revit_path, output_path):
                return self._create_conversion_result(revit_file, output_name, "success", complex_id)
            
            # Method 2: Try using Blender (if available)
            if self._try_blender_conversion(revit_path, output_path):
                return self._create_conversion_result(revit_file, output_name, "success", complex_id)
            
            # Method 3: Create a placeholder glTF with building geometry
            if self._create_placeholder_gltf(revit_path, output_path, complex_id):
                return self._create_conversion_result(revit_file, output_name, "placeholder", complex_id)
            
            raise Exception("No conversion method available")
            
        except Exception as e:
            logger.error(f"❌ Error converting {revit_file}: {e}")
            return self._create_conversion_result(revit_file, "", "failed", complex_id, str(e))
    
    def _try_freecad_conversion(self, input_path: str, output_path: str) -> bool:
        """Try converting using FreeCAD"""
        try:
            # This would require FreeCAD to be installed
            # For now, return False to indicate it's not available
            return False
        except Exception as e:
            logger.debug(f"FreeCAD conversion not available: {e}")
            return False
    
    def _try_blender_conversion(self, input_path: str, output_path: str) -> bool:
        """Try converting using Blender"""
        try:
            # This would require Blender to be installed
            # For now, return False to indicate it's not available
            return False
        except Exception as e:
            logger.debug(f"Blender conversion not available: {e}")
            return False
    
    def _create_placeholder_gltf(self, revit_path: str, output_path: str, complex_id: str) -> bool:
        """Create a placeholder glTF file with building geometry"""
        try:
            # Get file size for building dimensions
            file_size = os.path.getsize(revit_path)
            
            # Create a simple building geometry based on file size
            building_height = min(max(file_size / 1000000, 5), 20)  # 5-20 meters
            building_width = min(max(file_size / 2000000, 3), 15)   # 3-15 meters
            building_depth = building_width * 0.8
            
            # Create glTF JSON structure
            gltf_data = {
                "asset": {
                    "version": "2.0",
                    "generator": "RevitConverter"
                },
                "scene": 0,
                "scenes": [{
                    "nodes": [0]
                }],
                "nodes": [{
                    "mesh": 0,
                    "name": f"Building_{complex_id}"
                }],
                "meshes": [{
                    "primitives": [{
                        "attributes": {
                            "POSITION": 0,
                            "NORMAL": 1
                        },
                        "indices": 2,
                        "mode": 4
                    }]
                }],
                "accessors": [
                    # Position accessor
                    {
                        "bufferView": 0,
                        "componentType": 5126,
                        "count": 24,
                        "type": "VEC3",
                        "max": [building_width/2, building_height, building_depth/2],
                        "min": [-building_width/2, 0, -building_depth/2]
                    },
                    # Normal accessor
                    {
                        "bufferView": 1,
                        "componentType": 5126,
                        "count": 24,
                        "type": "VEC3"
                    },
                    # Index accessor
                    {
                        "bufferView": 2,
                        "componentType": 5123,
                        "count": 36,
                        "type": "SCALAR"
                    }
                ],
                "bufferViews": [
                    # Position buffer view
                    {
                        "buffer": 0,
                        "byteOffset": 0,
                        "byteLength": 288,
                        "target": 34962
                    },
                    # Normal buffer view
                    {
                        "buffer": 0,
                        "byteOffset": 288,
                        "byteLength": 288,
                        "target": 34962
                    },
                    # Index buffer view
                    {
                        "buffer": 0,
                        "byteOffset": 576,
                        "byteLength": 72,
                        "target": 34963
                    }
                ],
                "buffers": [{
                    "uri": "data:application/octet-stream;base64," + self._create_building_geometry_base64(building_width, building_height, building_depth),
                    "byteLength": 648
                }],
                "materials": [{
                    "name": "BuildingMaterial",
                    "pbrMetallicRoughness": {
                        "baseColorFactor": [0.3, 0.8, 0.3, 1.0],
                        "metallicFactor": 0.0,
                        "roughnessFactor": 0.8
                    }
                }]
            }
            
            # Save as GLB (binary glTF)
            self._save_as_glb(gltf_data, output_path)
            
            logger.info(f"✅ Created placeholder glTF for {complex_id}")
            return True
            
        except Exception as e:
            logger.error(f"❌ Error creating placeholder glTF: {e}")
            return False
    
    def _create_building_geometry_base64(self, width: float, height: float, depth: float) -> str:
        """Create base64 encoded building geometry data"""
        import base64
        import struct
        
        # Building vertices (8 corners of a box)
        vertices = [
            # Front face
            [-width/2, 0, -depth/2], [width/2, 0, -depth/2], [width/2, height, -depth/2], [-width/2, height, -depth/2],
            # Back face
            [-width/2, 0, depth/2], [width/2, 0, depth/2], [width/2, height, depth/2], [-width/2, height, depth/2],
            # Top face
            [-width/2, height, -depth/2], [width/2, height, -depth/2], [width/2, height, depth/2], [-width/2, height, depth/2],
            # Bottom face
            [-width/2, 0, -depth/2], [width/2, 0, -depth/2], [width/2, 0, depth/2], [-width/2, 0, depth/2],
            # Left face
            [-width/2, 0, -depth/2], [-width/2, height, -depth/2], [-width/2, height, depth/2], [-width/2, 0, depth/2],
            # Right face
            [width/2, 0, -depth/2], [width/2, height, -depth/2], [width/2, height, depth/2], [width/2, 0, depth/2]
        ]
        
        # Normals (simplified - one normal per face)
        normals = [[0, 0, -1]] * 4 + [[0, 0, 1]] * 4 + [[0, 1, 0]] * 4 + [[0, -1, 0]] * 4 + [[-1, 0, 0]] * 4 + [[1, 0, 0]] * 4
        
        # Indices for triangles
        indices = [
            # Front face
            0, 1, 2, 0, 2, 3,
            # Back face
            4, 7, 6, 4, 6, 5,
            # Top face
            8, 11, 10, 8, 10, 9,
            # Bottom face
            12, 15, 14, 12, 14, 13,
            # Left face
            16, 19, 18, 16, 18, 17,
            # Right face
            20, 23, 22, 20, 22, 21
        ]
        
        # Convert to binary
        binary_data = b''
        
        # Vertices
        for vertex in vertices:
            binary_data += struct.pack('<fff', *vertex)
        
        # Normals
        for normal in normals:
            binary_data += struct.pack('<fff', *normal)
        
        # Indices
        for index in indices:
            binary_data += struct.pack('<H', index)
        
        return base64.b64encode(binary_data).decode('ascii')
    
    def _save_as_glb(self, gltf_data: Dict, output_path: str):
        """Save glTF data as GLB file"""
        import json
        
        # For now, save as JSON glTF (easier to debug)
        # In production, you'd want to save as binary GLB
        json_path = output_path.replace('.glb', '.gltf')
        with open(json_path, 'w') as f:
            json.dump(gltf_data, f, indent=2)
        
        # Also create a simple GLB file for compatibility
        with open(output_path, 'wb') as f:
            # Write GLB header
            f.write(b'glTF')
            f.write((2).to_bytes(4, 'little'))  # Version
            f.write((0).to_bytes(4, 'little'))  # Total length (placeholder)
            
            # Write JSON chunk
            json_str = json.dumps(gltf_data, separators=(',', ':'))
            json_bytes = json_str.encode('utf-8')
            json_length = len(json_bytes)
            
            # Pad to 4-byte boundary
            while json_length % 4 != 0:
                json_bytes += b' '
                json_length += 1
            
            f.write(json_length.to_bytes(4, 'little'))
            f.write(b'JSON')
            f.write(json_bytes)
            
            # Update total length
            total_length = 12 + 8 + json_length
            f.seek(4)
            f.write(total_length.to_bytes(4, 'little'))
    
    def _create_conversion_result(self, input_file: str, output_file: str, status: str, complex_id: str, error: str = "") -> Dict:
        """Create conversion result dictionary"""
        result = {
            "input_file": input_file,
            "output_file": output_file,
            "complex_id": complex_id,
            "status": status,
            "timestamp": self._get_timestamp()
        }
        
        if status == "success":
            result["message"] = f"Successfully converted {input_file} to glTF"
        elif status == "placeholder":
            result["message"] = f"Created placeholder glTF for {input_file} (Revit conversion not available)"
        else:
            result["message"] = f"Failed to convert {input_file}: {error}"
        
        return result
    
    def _get_timestamp(self) -> str:
        """Get current timestamp"""
        from datetime import datetime
        return datetime.now().isoformat()
    
    def get_conversion_status(self, complex_id: str) -> Optional[Dict]:
        """Get conversion status for a complex"""
        return self.conversion_status.get(complex_id)
    
    def list_converted_models(self) -> List[Dict]:
        """List all converted models"""
        models = []
        for filename in os.listdir(self.output_dir):
            if filename.endswith(('.glb', '.gltf')):
                complex_id = filename.split('_')[0]
                models.append({
                    "complex_id": complex_id,
                    "filename": filename,
                    "file_path": os.path.join(self.output_dir, filename),
                    "file_size": os.path.getsize(os.path.join(self.output_dir, filename))
                })
        return models

# Global instance
revit_converter = RevitConverter()

def convert_complex_1132():
    """Convert the complex 1132 Revit model"""
    try:
        result = revit_converter.convert_revit_to_gltf("1132.rvt", "1132")
        print(f"Conversion result: {result}")
        return result
    except Exception as e:
        print(f"Error converting complex 1132: {e}")
        return None

if __name__ == "__main__":
    convert_complex_1132()
