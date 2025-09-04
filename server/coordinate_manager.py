#!/usr/bin/env python3
"""
Coordinate Manager for BIM Integration
Handles precise coordinate transformations between different coordinate systems
"""

import pyproj
import logging
from typing import Dict, Tuple, Optional
import numpy as np

logger = logging.getLogger(__name__)

class CoordinateManager:
    def __init__(self):
        """Initialize coordinate manager with Dutch coordinate systems"""
        # Dutch coordinate systems
        self.coordinate_systems = {
            'RD_New': 'EPSG:28992',      # Dutch coordinate system
            'WGS84': 'EPSG:4326',        # Global coordinates
            'ETRS89': 'EPSG:4258',       # European system
            'Web_Mercator': 'EPSG:3857'  # Web mapping standard
        }
        
        # Initialize transformers
        self.transformers = {
            'wgs84_to_rd': pyproj.Transformer.from_crs(
                "EPSG:4326", "EPSG:28992", always_xy=True
            ),
            'rd_to_wgs84': pyproj.Transformer.from_crs(
                "EPSG:28992", "EPSG:4326", always_xy=True
            ),
            'wgs84_to_web_mercator': pyproj.Transformer.from_crs(
                "EPSG:4326", "EPSG:3857", always_xy=True
            ),
            'web_mercator_to_wgs84': pyproj.Transformer.from_crs(
                "EPSG:3857", "EPSG:4326", always_xy=True
            )
        }
        
        # Dutch RD_New origin (Amersfoort)
        self.rd_origin = {
            'lat': 52.15517440,
            'lng': 5.38720621
        }
    
    def wgs84_to_rd_new(self, lat: float, lng: float) -> Dict[str, float]:
        """
        Convert WGS84 coordinates to Dutch RD_New coordinate system
        
        Args:
            lat: Latitude in decimal degrees
            lng: Longitude in decimal degrees
            
        Returns:
            Dictionary with x, y coordinates in RD_New system
        """
        try:
            x, y = self.transformers['wgs84_to_rd'].transform(lng, lat)
            return {
                'x': float(x),
                'y': float(y),
                'source': 'WGS84',
                'target': 'RD_New'
            }
        except Exception as e:
            logger.error(f"Error converting WGS84 to RD_New: {e}")
            raise
    
    def rd_new_to_wgs84(self, x: float, y: float) -> Dict[str, float]:
        """
        Convert Dutch RD_New coordinates to WGS84
        
        Args:
            x: X coordinate in RD_New system
            y: Y coordinate in RD_New system
            
        Returns:
            Dictionary with lat, lng coordinates in WGS84
        """
        try:
            lng, lat = self.transformers['rd_to_wgs84'].transform(x, y)
            return {
                'lat': float(lat),
                'lng': float(lng),
                'source': 'RD_New',
                'target': 'WGS84'
            }
        except Exception as e:
            logger.error(f"Error converting RD_New to WGS84: {e}")
            raise
    
    def wgs84_to_web_mercator(self, lat: float, lng: float) -> Dict[str, float]:
        """
        Convert WGS84 coordinates to Web Mercator (for web mapping)
        
        Args:
            lat: Latitude in decimal degrees
            lng: Longitude in decimal degrees
            
        Returns:
            Dictionary with x, y coordinates in Web Mercator
        """
        try:
            x, y = self.transformers['wgs84_to_web_mercator'].transform(lng, lat)
            return {
                'x': float(x),
                'y': float(y),
                'source': 'WGS84',
                'target': 'Web_Mercator'
            }
        except Exception as e:
            logger.error(f"Error converting WGS84 to Web Mercator: {e}")
            raise
    
    def calculate_distance(self, coord1: Dict, coord2: Dict) -> float:
        """
        Calculate distance between two coordinates in meters
        
        Args:
            coord1: First coordinate {lat, lng}
            coord2: Second coordinate {lat, lng}
            
        Returns:
            Distance in meters
        """
        try:
            # Use Haversine formula for accurate distance calculation
            lat1, lng1 = coord1['lat'], coord1['lng']
            lat2, lng2 = coord2['lat'], coord2['lng']
            
            # Convert to radians
            lat1_rad = np.radians(lat1)
            lng1_rad = np.radians(lng1)
            lat2_rad = np.radians(lat2)
            lng2_rad = np.radians(lng2)
            
            # Haversine formula
            dlat = lat2_rad - lat1_rad
            dlng = lng2_rad - lng1_rad
            
            a = (np.sin(dlat/2)**2 + 
                 np.cos(lat1_rad) * np.cos(lat2_rad) * np.sin(dlng/2)**2)
            c = 2 * np.arcsin(np.sqrt(a))
            
            # Earth radius in meters
            earth_radius = 6371000
            
            distance = earth_radius * c
            return float(distance)
            
        except Exception as e:
            logger.error(f"Error calculating distance: {e}")
            raise
    
    def calculate_bearing(self, coord1: Dict, coord2: Dict) -> float:
        """
        Calculate bearing between two coordinates in degrees
        
        Args:
            coord1: First coordinate {lat, lng}
            coord2: Second coordinate {lat, lng}
            
        Returns:
            Bearing in degrees (0-360)
        """
        try:
            lat1, lng1 = np.radians(coord1['lat']), np.radians(coord1['lng'])
            lat2, lng2 = np.radians(coord2['lat']), np.radians(coord2['lng'])
            
            dlng = lng2 - lng1
            
            y = np.sin(dlng) * np.cos(lat2)
            x = np.cos(lat1) * np.sin(lat2) - np.sin(lat1) * np.cos(lat2) * np.cos(dlng)
            
            bearing = np.degrees(np.arctan2(y, x))
            
            # Normalize to 0-360
            bearing = (bearing + 360) % 360
            
            return float(bearing)
            
        except Exception as e:
            logger.error(f"Error calculating bearing: {e}")
            raise
    
    def create_transformation_matrix(self, 
                                   source_coords: Dict, 
                                   target_coords: Dict,
                                   scale: float = 1.0) -> np.ndarray:
        """
        Create transformation matrix for precise model placement
        
        Args:
            source_coords: Source coordinate system {lat, lng}
            target_coords: Target coordinate system {lat, lng}
            scale: Scale factor for model
            
        Returns:
            4x4 transformation matrix
        """
        try:
            # Calculate translation
            distance = self.calculate_distance(source_coords, target_coords)
            bearing = self.calculate_bearing(source_coords, target_coords)
            
            # Convert to local coordinates
            dx = distance * np.cos(np.radians(bearing))
            dy = distance * np.sin(np.radians(bearing))
            
            # Create transformation matrix
            transform_matrix = np.eye(4)
            transform_matrix[0, 3] = dx
            transform_matrix[1, 3] = dy
            transform_matrix[0, 0] = scale
            transform_matrix[1, 1] = scale
            transform_matrix[2, 2] = scale
            
            return transform_matrix
            
        except Exception as e:
            logger.error(f"Error creating transformation matrix: {e}")
            raise
    
    def validate_coordinates(self, lat: float, lng: float) -> bool:
        """
        Validate coordinate values
        
        Args:
            lat: Latitude
            lng: Longitude
            
        Returns:
            True if coordinates are valid
        """
        try:
            # Check latitude range (-90 to 90)
            if not -90 <= lat <= 90:
                return False
            
            # Check longitude range (-180 to 180)
            if not -180 <= lng <= 180:
                return False
            
            # Check for NaN or infinite values
            if np.isnan(lat) or np.isnan(lng) or np.isinf(lat) or np.isinf(lng):
                return False
            
            return True
            
        except Exception as e:
            logger.error(f"Error validating coordinates: {e}")
            return False
    
    def get_coordinate_system_info(self, system_name: str) -> Dict:
        """
        Get information about a coordinate system
        
        Args:
            system_name: Name of coordinate system
            
        Returns:
            Dictionary with coordinate system information
        """
        try:
            if system_name not in self.coordinate_systems:
                raise ValueError(f"Unknown coordinate system: {system_name}")
            
            epsg_code = self.coordinate_systems[system_name]
            
            # Get CRS information
            crs = pyproj.CRS(epsg_code)
            
            return {
                'name': system_name,
                'epsg_code': epsg_code,
                'description': str(crs),
                'area_of_use': str(crs.area_of_use) if hasattr(crs, 'area_of_use') and crs.area_of_use else None,
                'datum': str(crs.datum) if hasattr(crs, 'datum') and crs.datum else None
            }
            
        except Exception as e:
            logger.error(f"Error getting coordinate system info: {e}")
            raise

# Global instance
coordinate_manager = CoordinateManager()
