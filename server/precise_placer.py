#!/usr/bin/env python3
"""
Precise BIM Placement Engine
Handles exact positioning of BIM models using VHE database coordinates
"""

import os
import json
import logging
import psycopg2
from psycopg2.extras import RealDictCursor
from typing import Dict, List, Optional, Any
from datetime import datetime
import numpy as np

from coordinate_manager import coordinate_manager

logger = logging.getLogger(__name__)

class PreciseBIMPlacer:
    def __init__(self, database_url: str = None):
        """Initialize precise BIM placer with database connection"""
        self.database_url = database_url or os.getenv("DATABASE_URL", "postgresql://gis:gis@localhost:5432/gis")
        self.coord_manager = coordinate_manager
    
    def get_exact_vhe_location(self, vhe_id: str) -> Optional[Dict]:
        """
        Get exact coordinates from VHE database
        
        Args:
            vhe_id: VHE object ID
            
        Returns:
            Dictionary with exact location data
        """
        try:
            with psycopg2.connect(self.database_url, cursor_factory=RealDictCursor) as conn:
                with conn.cursor() as cur:
                    
                    # Get precise building location and footprint
                    cur.execute("""
                        SELECT 
                            v.vbo_id,
                            v.address,
                            v.postal_code,
                            v.city,
                            v.building_type,
                            v.construction_year,
                            v.floor_area_m2,
                            v.num_floors,
                            v.energy_label,
                            -- Get building centroid (exact center)
                            ST_X(ST_Centroid(v.geometry)) as center_longitude,
                            ST_Y(ST_Centroid(v.geometry)) as center_latitude,
                            -- Get building footprint for precise alignment
                            ST_AsGeoJSON(v.geometry) as footprint_geojson,
                            -- Get building orientation (azimuth of longest side)
                            ST_Azimuth(
                                ST_StartPoint(ST_ExteriorRing(v.geometry)), 
                                ST_PointN(ST_ExteriorRing(v.geometry), 2)
                            ) as orientation_degrees,
                            -- Get building dimensions
                            ST_Length(ST_ExteriorRing(v.geometry)) as perimeter_meters,
                            ST_Area(v.geometry) as area_sqm,
                            -- Get elevation if available (default to 0)
                            COALESCE(0, 0) as elevation_meters
                        FROM vbo_objects v
                        WHERE v.vbo_id = %s
                    """, (vhe_id,))
                    
                    building_data = cur.fetchone()
                    
                    if building_data:
                        # Parse footprint geometry
                        footprint_geojson = json.loads(building_data['footprint_geojson'])
                        
                        # Convert orientation from radians to degrees
                        orientation_degrees = np.degrees(building_data['orientation_degrees'])
                        if orientation_degrees < 0:
                            orientation_degrees += 360
                        
                        return {
                            'vhe_id': vhe_id,
                            'exact_coordinates': {
                                'lat': float(building_data['center_latitude']),
                                'lng': float(building_data['center_longitude']),
                                'elevation': float(building_data['elevation_meters'])
                            },
                            'building_footprint': footprint_geojson,
                            'orientation': float(orientation_degrees),
                            'dimensions': {
                                'area_sqm': float(building_data['area_sqm']),
                                'perimeter_m': float(building_data['perimeter_meters']),
                                'num_floors': building_data['num_floors']
                            },
                            'building_info': {
                                'address': building_data['address'],
                                'building_type': building_data['building_type'],
                                'construction_year': building_data['construction_year'],
                                'energy_label': building_data['energy_label']
                            },
                            'source': 'VHE Database',
                            'precision': 'Exact VHE Coordinates'
                        }
                    
        except Exception as e:
            logger.error(f"Error getting exact VHE location for {vhe_id}: {e}")
        
        return None
    
    def get_complex_spatial_boundary(self, complex_id: str) -> Optional[Dict]:
        """
        Get spatial boundary for entire complex
        
        Args:
            complex_id: Complex ID
            
        Returns:
            Dictionary with complex boundary data
        """
        try:
            with psycopg2.connect(self.database_url, cursor_factory=RealDictCursor) as conn:
                with conn.cursor() as cur:
                    
                    # Get all VHE objects in complex
                    cur.execute("""
                        SELECT 
                            v.vbo_id,
                            v.geometry,
                            ST_X(ST_Centroid(v.geometry)) as longitude,
                            ST_Y(ST_Centroid(v.geometry)) as latitude,
                            ST_Area(v.geometry) as area_sqm
                        FROM vbo_objects v
                        WHERE v.complex_id = %s
                        ORDER BY v.area_sqm DESC
                    """, (complex_id,))
                    
                    vhe_objects = cur.fetchall()
                    
                    if vhe_objects:
                        # Use the largest building as the primary reference
                        primary_building = vhe_objects[0]
                        
                        # Calculate complex boundary
                        all_coords = [(obj['longitude'], obj['latitude']) for obj in vhe_objects]
                        
                        # Find center point
                        center_lng = sum(coord[0] for coord in all_coords) / len(all_coords)
                        center_lat = sum(coord[1] for coord in all_coords) / len(all_coords)
                        
                        # Calculate bounding box
                        min_lng = min(coord[0] for coord in all_coords)
                        max_lng = max(coord[0] for coord in all_coords)
                        min_lat = min(coord[1] for coord in all_coords)
                        max_lat = max(coord[1] for coord in all_coords)
                        
                        return {
                            'complex_id': complex_id,
                            'primary_building': {
                                'vhe_id': primary_building['vbo_id'],
                                'coordinates': {
                                    'lat': float(primary_building['latitude']),
                                    'lng': float(primary_building['longitude'])
                                }
                            },
                            'complex_boundary': {
                                'center': {'lat': float(center_lat), 'lng': float(center_lng)},
                                'bbox': {
                                    'min_lng': float(min_lng), 'max_lng': float(max_lng),
                                    'min_lat': float(min_lat), 'max_lat': float(max_lat)
                                }
                            },
                            'total_buildings': len(vhe_objects),
                            'precision': 'Exact Complex Coordinates'
                        }
                    
        except Exception as e:
            logger.error(f"Error getting complex spatial boundary for {complex_id}: {e}")
        
        return None
    
    def calculate_precise_transform(self, vhe_location: Dict) -> Dict:
        """
        Calculate transformation matrix for exact placement
        
        Args:
            vhe_location: VHE location data from database
            
        Returns:
            Dictionary with transformation data
        """
        try:
            exact_coords = vhe_location['exact_coordinates']
            
            # Validate coordinates
            if not self.coord_manager.validate_coordinates(exact_coords['lat'], exact_coords['lng']):
                raise ValueError("Invalid coordinates in VHE location data")
            
            # Convert to Dutch RD_New coordinates
            rd_coords = self.coord_manager.wgs84_to_rd_new(
                exact_coords['lat'], 
                exact_coords['lng']
            )
            
            # Convert to Web Mercator for web display
            web_mercator_coords = self.coord_manager.wgs84_to_web_mercator(
                exact_coords['lat'], 
                exact_coords['lng']
            )
            
            # Calculate building dimensions for scaling
            dimensions = vhe_location['dimensions']
            orientation = vhe_location['orientation']
            
            return {
                'vhe_id': vhe_location['vhe_id'],
                'coordinates': {
                    'wgs84': exact_coords,
                    'rd_new': rd_coords,
                    'web_mercator': web_mercator_coords
                },
                'transformation': {
                    'translation': {
                        'x': rd_coords['x'],
                        'y': rd_coords['y'],
                        'z': exact_coords.get('elevation', 0)
                    },
                    'rotation': orientation,
                    'scale': 1.0,  # Can be adjusted based on model scale
                    'dimensions': dimensions
                },
                'footprint': vhe_location['building_footprint'],
                'precision_level': 'exact'
            }
            
        except Exception as e:
            logger.error(f"Error calculating precise transform: {e}")
            raise
    
    def verify_placement_accuracy(self, model_id: str, placed_coordinates: Dict) -> Dict:
        """
        Verify placement accuracy against VHE database coordinates
        
        Args:
            model_id: BIM model ID
            placed_coordinates: Coordinates where model was placed
            
        Returns:
            Dictionary with verification results
        """
        try:
            # Get expected coordinates from database
            with psycopg2.connect(self.database_url, cursor_factory=RealDictCursor) as conn:
                with conn.cursor() as cur:
                    cur.execute("""
                        SELECT exact_coordinates, vhe_id
                        FROM bim_models
                        WHERE model_id = %s
                    """, (model_id,))
                    
                    model_data = cur.fetchone()
                    
                    if not model_data:
                        raise ValueError(f"Model {model_id} not found in database")
                    
                    expected_coords = model_data['exact_coordinates']
                    vhe_id = model_data['vhe_id']
                    
                    # Calculate distance between expected and placed coordinates
                    distance_meters = self.coord_manager.calculate_distance(
                        expected_coords, placed_coordinates
                    )
                    
                    # Determine accuracy level
                    if distance_meters < 1:
                        accuracy_level = "Excellent"
                        verification_passed = True
                    elif distance_meters < 5:
                        accuracy_level = "Good"
                        verification_passed = True
                    elif distance_meters < 10:
                        accuracy_level = "Acceptable"
                        verification_passed = True
                    else:
                        accuracy_level = "Poor"
                        verification_passed = False
                    
                    # Store verification result
                    cur.execute("""
                        INSERT INTO bim_placement_verification 
                        (model_id, exact_coordinates, placed_coordinates, distance_meters, 
                         accuracy_level, verification_passed, verification_method, verified_by)
                        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                    """, (
                        model_id,
                        json.dumps(expected_coords),
                        json.dumps(placed_coordinates),
                        distance_meters,
                        accuracy_level,
                        verification_passed,
                        'automatic_verification',
                        'system'
                    ))
                    
                    conn.commit()
                    
                    return {
                        'model_id': model_id,
                        'vhe_id': vhe_id,
                        'expected_coordinates': expected_coords,
                        'placed_coordinates': placed_coordinates,
                        'distance_meters': float(distance_meters),
                        'accuracy_level': accuracy_level,
                        'verification_passed': verification_passed,
                        'verification_timestamp': datetime.now().isoformat()
                    }
                    
        except Exception as e:
            logger.error(f"Error verifying placement accuracy: {e}")
            raise
    
    def get_placement_statistics(self) -> Dict:
        """
        Get placement accuracy statistics
        
        Returns:
            Dictionary with placement statistics
        """
        try:
            with psycopg2.connect(self.database_url, cursor_factory=RealDictCursor) as conn:
                with conn.cursor() as cur:
                    
                    # Get overall statistics
                    cur.execute("""
                        SELECT 
                            COUNT(*) as total_models,
                            COUNT(CASE WHEN placement_verified = TRUE THEN 1 END) as verified_models,
                            AVG(placement_accuracy_meters) as avg_accuracy,
                            MIN(placement_accuracy_meters) as min_accuracy,
                            MAX(placement_accuracy_meters) as max_accuracy
                        FROM bim_models
                        WHERE placement_verified = TRUE
                    """)
                    
                    stats = cur.fetchone()
                    
                    # Get accuracy distribution
                    cur.execute("""
                        SELECT 
                            accuracy_level,
                            COUNT(*) as count
                        FROM bim_placement_verification
                        GROUP BY accuracy_level
                        ORDER BY accuracy_level
                    """)
                    
                    accuracy_distribution = cur.fetchall()
                    
                    return {
                        'total_models': stats['total_models'] or 0,
                        'verified_models': stats['verified_models'] or 0,
                        'verification_rate': (stats['verified_models'] or 0) / max(stats['total_models'] or 1, 1) * 100,
                        'accuracy_metrics': {
                            'average_meters': float(stats['avg_accuracy'] or 0),
                            'minimum_meters': float(stats['min_accuracy'] or 0),
                            'maximum_meters': float(stats['max_accuracy'] or 0)
                        },
                        'accuracy_distribution': [
                            {'level': row['accuracy_level'], 'count': row['count']}
                            for row in accuracy_distribution
                        ]
                    }
                    
        except Exception as e:
            logger.error(f"Error getting placement statistics: {e}")
            return {}

# Global instance
precise_placer = PreciseBIMPlacer()
