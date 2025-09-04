#!/usr/bin/env python3
"""
Proximity Analyzer for GIS Portal
Analyzes spatial relationships between shapes to determine orientation
"""

import math
from typing import Dict, List, Tuple, Optional
from shapely.geometry import Point, Polygon, MultiPolygon
from shapely.ops import unary_union
import numpy as np

class ProximityAnalyzer:
    def __init__(self):
        self.gebouw_shapes = []
        self.prive_shapes = []
        self.orientation_cache = {}
        
    def add_gebouw_shape(self, shape_id: str, geometry: Dict, properties: Dict):
        """Add a building shape for reference"""
        try:
            if geometry['type'] == 'Polygon':
                shapely_geom = Polygon(geometry['coordinates'][0])
            elif geometry['type'] == 'MultiPolygon':
                shapely_geom = MultiPolygon([Polygon(coords[0]) for coords in geometry['coordinates']])
            else:
                return
                
            self.gebouw_shapes.append({
                'id': shape_id,
                'geometry': shapely_geom,
                'properties': properties,
                'centroid': shapely_geom.centroid
            })
        except Exception as e:
            print(f"Error adding gebouw shape {shape_id}: {e}")
    
    def add_prive_shape(self, shape_id: str, geometry: Dict, properties: Dict):
        """Add a private outdoor space shape for analysis"""
        try:
            if geometry['type'] == 'Polygon':
                shapely_geom = Polygon(geometry['coordinates'][0])
            elif geometry['type'] == 'MultiPolygon':
                shapely_geom = MultiPolygon([Polygon(coords[0]) for coords in geometry['coordinates']])
            else:
                return
                
            self.prive_shapes.append({
                'id': shape_id,
                'geometry': shapely_geom,
                'properties': properties,
                'centroid': shapely_geom.centroid
            })
        except Exception as e:
            print(f"Error adding prive shape {shape_id}: {e}")
    
    def calculate_orientation(self, prive_shape: Dict, gebouw_shape: Dict) -> Dict:
        """Calculate the orientation of prive shape relative to gebouw shape"""
        prive_centroid = prive_shape['centroid']
        gebouw_centroid = gebouw_shape['centroid']
        
        # Calculate vector from gebouw to prive
        dx = prive_centroid.x - gebouw_centroid.x
        dy = prive_centroid.y - gebouw_centroid.y
        
        # Calculate distance
        distance = math.sqrt(dx*dx + dy*dy)
        
        # Calculate angle in degrees (0-360)
        angle_rad = math.atan2(dy, dx)
        angle_deg = math.degrees(angle_rad)
        
        # Normalize to 0-360
        if angle_deg < 0:
            angle_deg += 360
            
        # Determine cardinal direction
        cardinal_direction = self._angle_to_cardinal(angle_deg)
        
        # Calculate intercardinal direction (Northeast, Southwest, etc.)
        intercardinal_direction = self._angle_to_intercardinal(angle_deg)
        
        return {
            'distance': distance,
            'angle_degrees': angle_deg,
            'cardinal': cardinal_direction,
            'intercardinal': intercardinal_direction,
            'dx': dx,
            'dy': dy
        }
    
    def _angle_to_cardinal(self, angle: float) -> str:
        """Convert angle to cardinal direction"""
        # Define cardinal directions with their angle ranges
        directions = [
            ('North', 315, 45),
            ('East', 45, 135),
            ('South', 135, 225),
            ('West', 225, 315)
        ]
        
        for direction, start, end in directions:
            if start <= angle < end:
                return direction
        return 'North'  # Default
    
    def _angle_to_intercardinal(self, angle: float) -> str:
        """Convert angle to intercardinal direction"""
        # Define intercardinal directions with their angle ranges
        directions = [
            ('North', 337.5, 22.5),
            ('Northeast', 22.5, 67.5),
            ('East', 67.5, 112.5),
            ('Southeast', 112.5, 157.5),
            ('South', 157.5, 202.5),
            ('Southwest', 202.5, 247.5),
            ('West', 247.5, 292.5),
            ('Northwest', 292.5, 337.5)
        ]
        
        for direction, start, end in directions:
            if start <= angle < end:
                return direction
        return 'North'  # Default
    
    def find_nearest_gebouw(self, prive_shape: Dict, max_distance: float = 0.01) -> Optional[Dict]:
        """Find the nearest building to a private outdoor space"""
        nearest = None
        min_distance = float('inf')
        
        for gebouw in self.gebouw_shapes:
            distance = prive_shape['centroid'].distance(gebouw['centroid'])
            if distance < min_distance and distance <= max_distance:
                min_distance = distance
                nearest = gebouw
        
        return nearest
    
    def analyze_all_orientations(self, max_distance: float = 0.1) -> Dict:
        """Analyze orientation of all private outdoor spaces"""
        results = {}
        
        print(f"🔍 Analyzing {len(self.prive_shapes)} private outdoor spaces...")
        print(f"🔍 Found {len(self.gebouw_shapes)} building shapes...")
        
        for prive in self.prive_shapes:
            # Try to find the nearest building with increasing distance
            nearest_gebouw = None
            test_distance = max_distance
            
            # Try multiple distance thresholds
            for multiplier in [1, 5, 10, 50, 100]:
                test_distance = max_distance * multiplier
                nearest_gebouw = self.find_nearest_gebouw(prive, test_distance)
                if nearest_gebouw:
                    break
            
            if nearest_gebouw:
                orientation = self.calculate_orientation(prive, nearest_gebouw)
                results[prive['id']] = {
                    'prive_id': prive['id'],
                    'gebouw_id': nearest_gebouw['id'],
                    'orientation': orientation,
                    'prive_properties': prive['properties'],
                    'gebouw_properties': nearest_gebouw['properties']
                }
            else:
                # If no building found at all, create a default entry
                results[prive['id']] = {
                    'prive_id': prive['id'],
                    'gebouw_id': 'unknown',
                    'orientation': {'cardinal': 'unknown', 'intercardinal': 'unknown', 'distance': 0},
                    'prive_properties': prive['properties'],
                    'gebouw_properties': {}
                }
        
        print(f"✅ Analyzed {len(results)} orientations")
        return results
    
    def search_by_direction(self, direction_query: str, max_distance: float = 0.1) -> List[Dict]:
        """Search for private outdoor spaces by direction"""
        # Normalize the query
        query_lower = direction_query.lower().strip()
        
        # Analyze all orientations
        orientations = self.analyze_all_orientations(max_distance)
        
        matching_results = []
        
        for prive_id, data in orientations.items():
            orientation = data['orientation']
            
            # Check if the orientation matches the query
            if self._matches_direction_query(query_lower, orientation):
                matching_results.append(data)
        
        return matching_results
    
    def _matches_direction_query(self, query: str, orientation: Dict) -> bool:
        """Check if orientation matches the direction query"""
        cardinal = orientation['cardinal'].lower()
        intercardinal = orientation['intercardinal'].lower()
        
        # Handle unknown orientations
        if cardinal == 'unknown' or intercardinal == 'unknown':
            return False
        
        # Common direction keywords
        direction_keywords = {
            'north': ['north', 'n', 'noord'],
            'south': ['south', 's', 'zuid'],
            'east': ['east', 'e', 'oost'],
            'west': ['west', 'w', 'westen'],
            'northeast': ['northeast', 'ne', 'noordoost'],
            'northwest': ['northwest', 'nw', 'noordwest'],
            'southeast': ['southeast', 'se', 'zuidoost'],
            'southwest': ['southwest', 'sw', 'zuidwest']
        }
        
        # Check for exact matches
        for direction, keywords in direction_keywords.items():
            if any(keyword in query for keyword in keywords):
                # Check if the requested direction matches either cardinal or intercardinal
                if direction == cardinal or direction == intercardinal:
                    return True
        
        return False
    
    def get_orientation_statistics(self, max_distance: float = 0.1) -> Dict:
        """Get statistics about orientations"""
        orientations = self.analyze_all_orientations(max_distance)
        
        cardinal_counts = {}
        intercardinal_counts = {}
        distances = []
        
        for data in orientations.values():
            orientation = data['orientation']
            
            # Count cardinal directions
            cardinal = orientation['cardinal']
            cardinal_counts[cardinal] = cardinal_counts.get(cardinal, 0) + 1
            
            # Count intercardinal directions
            intercardinal = orientation['intercardinal']
            intercardinal_counts[intercardinal] = intercardinal_counts.get(intercardinal, 0) + 1
            
            # Collect distances
            distances.append(orientation['distance'])
        
        return {
            'total_analyzed': len(orientations),
            'cardinal_distribution': cardinal_counts,
            'intercardinal_distribution': intercardinal_counts,
            'average_distance': np.mean(distances) if distances else 0,
            'min_distance': min(distances) if distances else 0,
            'max_distance': max(distances) if distances else 0
        }
