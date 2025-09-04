#!/usr/bin/env python3
"""
BIM Viewer API
Provides endpoints for 3D BIM model viewing and interaction
"""

import os
import json
import logging
from pathlib import Path
from typing import Dict, Optional, List
import psycopg2
from psycopg2.extras import RealDictCursor
from datetime import datetime
from flask import Flask, jsonify, request, send_file, render_template
from flask_cors import CORS

logger = logging.getLogger(__name__)

class BIMViewerAPI:
    def __init__(self, database_url: str = None):
        """Initialize BIM Viewer API"""
        self.database_url = database_url or os.getenv("DATABASE_URL", "postgresql://gis:gis@localhost:5432/gis")
        
        # Directory paths
        self.web_models_dir = Path("web_models")
        self.web_models_dir.mkdir(exist_ok=True)
        
        # Initialize Flask app
        self.app = Flask(__name__)
        CORS(self.app)
        
        # Register routes
        self._register_routes()
    
    def _register_routes(self):
        """Register API routes"""
        
        @self.app.route('/api/bim/models', methods=['GET'])
        def get_bim_models():
            """Get list of available BIM models"""
            try:
                models = self._get_available_models()
                return jsonify({
                    'success': True,
                    'models': models,
                    'count': len(models)
                })
            except Exception as e:
                logger.error(f"Error getting BIM models: {e}")
                return jsonify({
                    'success': False,
                    'error': str(e)
                }), 500
        
        @self.app.route('/api/bim/models/<model_id>', methods=['GET'])
        def get_bim_model(model_id):
            """Get specific BIM model data"""
            try:
                model_data = self._get_model_data(model_id)
                if model_data:
                    return jsonify({
                        'success': True,
                        'model': model_data
                    })
                else:
                    return jsonify({
                        'success': False,
                        'error': 'Model not found'
                    }), 404
            except Exception as e:
                logger.error(f"Error getting BIM model {model_id}: {e}")
                return jsonify({
                    'success': False,
                    'error': str(e)
                }), 500
        
        @self.app.route('/api/bim/models/<model_id>/viewer', methods=['GET'])
        def get_bim_viewer(model_id):
            """Get BIM viewer configuration"""
            try:
                viewer_config = self._get_viewer_config(model_id)
                if viewer_config:
                    return jsonify({
                        'success': True,
                        'viewer_config': viewer_config
                    })
                else:
                    return jsonify({
                        'success': False,
                        'error': 'Viewer configuration not found'
                    }), 404
            except Exception as e:
                logger.error(f"Error getting viewer config for {model_id}: {e}")
                return jsonify({
                    'success': False,
                    'error': str(e)
                }), 500
        
        @self.app.route('/api/bim/models/<model_id>/geometry', methods=['GET'])
        def get_bim_geometry(model_id):
            """Get BIM model geometry data"""
            try:
                geometry_data = self._get_geometry_data(model_id)
                if geometry_data:
                    return jsonify({
                        'success': True,
                        'geometry': geometry_data
                    })
                else:
                    return jsonify({
                        'success': False,
                        'error': 'Geometry data not found'
                    }), 404
            except Exception as e:
                logger.error(f"Error getting geometry for {model_id}: {e}")
                return jsonify({
                    'success': False,
                    'error': str(e)
                }), 500
        
        @self.app.route('/api/bim/models/<model_id>/rooms', methods=['GET'])
        def get_bim_rooms(model_id):
            """Get BIM model room data"""
            try:
                rooms_data = self._get_rooms_data(model_id)
                return jsonify({
                    'success': True,
                    'rooms': rooms_data,
                    'count': len(rooms_data)
                })
            except Exception as e:
                logger.error(f"Error getting rooms for {model_id}: {e}")
                return jsonify({
                    'success': False,
                    'error': str(e)
                }), 500
        
        @self.app.route('/api/bim/models/<model_id>/placement', methods=['GET'])
        def get_bim_placement(model_id):
            """Get BIM model placement coordinates"""
            try:
                placement_data = self._get_placement_data(model_id)
                if placement_data:
                    return jsonify({
                        'success': True,
                        'placement': placement_data
                    })
                else:
                    return jsonify({
                        'success': False,
                        'error': 'Placement data not found'
                    }), 404
            except Exception as e:
                logger.error(f"Error getting placement for {model_id}: {e}")
                return jsonify({
                    'success': False,
                    'error': str(e)
                }), 500
        
        @self.app.route('/api/bim/viewer', methods=['GET'])
        def serve_viewer():
            """Serve the 3D viewer HTML page"""
            try:
                return render_template('bim_viewer.html')
            except Exception as e:
                logger.error(f"Error serving viewer: {e}")
                return jsonify({
                    'success': False,
                    'error': str(e)
                }), 500
    
    def _get_available_models(self) -> List[Dict]:
        """Get list of available BIM models from database"""
        try:
            with psycopg2.connect(self.database_url, cursor_factory=RealDictCursor) as conn:
                with conn.cursor() as cur:
                    cur.execute("""
                        SELECT 
                            model_id, complex_id, model_name, building_name,
                            conversion_status, last_conversion_at,
                            exact_coordinates, metadata
                        FROM bim_models 
                        WHERE conversion_status = 'web_ready'
                        ORDER BY last_conversion_at DESC
                    """)
                    
                    results = cur.fetchall()
                    models = []
                    
                    for result in results:
                        models.append({
                            'model_id': result['model_id'],
                            'complex_id': result['complex_id'],
                            'model_name': result['model_name'],
                            'building_name': result['building_name'],
                            'status': result['conversion_status'],
                            'last_updated': result['last_conversion_at'].isoformat() if result['last_conversion_at'] else None,
                            'coordinates': result['exact_coordinates'],
                            'has_viewer_config': 'viewer_config' in (result['metadata'] or {})
                        })
                    
                    return models
                    
        except Exception as e:
            logger.error(f"Error getting available models: {e}")
            return []
    
    def _get_model_data(self, model_id: str) -> Optional[Dict]:
        """Get complete model data including web model file"""
        try:
            # Get database record
            with psycopg2.connect(self.database_url, cursor_factory=RealDictCursor) as conn:
                with conn.cursor() as cur:
                    cur.execute("""
                        SELECT 
                            model_id, complex_id, model_name, building_name,
                            web_model_path, exact_coordinates, metadata,
                            conversion_status, last_conversion_at
                        FROM bim_models 
                        WHERE model_id = %s
                    """, (model_id,))
                    
                    result = cur.fetchone()
                    if not result:
                        return None
                    
                    # Load web model file
                    web_model_path = Path(result['web_model_path'])
                    if web_model_path.exists():
                        with open(web_model_path, 'r', encoding='utf-8') as f:
                            web_model_data = json.load(f)
                    else:
                        web_model_data = {}
                    
                    return {
                        'model_id': result['model_id'],
                        'complex_id': result['complex_id'],
                        'model_name': result['model_name'],
                        'building_name': result['building_name'],
                        'status': result['conversion_status'],
                        'last_updated': result['last_conversion_at'].isoformat() if result['last_conversion_at'] else None,
                        'coordinates': result['exact_coordinates'],
                        'metadata': result['metadata'],
                        'web_model': web_model_data
                    }
                    
        except Exception as e:
            logger.error(f"Error getting model data for {model_id}: {e}")
            return None
    
    def _get_viewer_config(self, model_id: str) -> Optional[Dict]:
        """Get viewer configuration for a model"""
        try:
            model_data = self._get_model_data(model_id)
            if model_data and 'web_model' in model_data:
                return model_data['web_model'].get('viewer_config', {})
            return None
        except Exception as e:
            logger.error(f"Error getting viewer config for {model_id}: {e}")
            return None
    
    def _get_geometry_data(self, model_id: str) -> Optional[Dict]:
        """Get geometry data for a model"""
        try:
            model_data = self._get_model_data(model_id)
            if model_data and 'web_model' in model_data:
                return model_data['web_model'].get('geometry', {})
            return None
        except Exception as e:
            logger.error(f"Error getting geometry for {model_id}: {e}")
            return None
    
    def _get_rooms_data(self, model_id: str) -> List[Dict]:
        """Get room data for a model"""
        try:
            model_data = self._get_model_data(model_id)
            if model_data and 'web_model' in model_data:
                return model_data['web_model'].get('rooms', [])
            return []
        except Exception as e:
            logger.error(f"Error getting rooms for {model_id}: {e}")
            return []
    
    def _get_placement_data(self, model_id: str) -> Optional[Dict]:
        """Get placement data for a model"""
        try:
            model_data = self._get_model_data(model_id)
            if model_data and 'web_model' in model_data:
                return model_data['web_model'].get('georeferencing', {})
            return None
        except Exception as e:
            logger.error(f"Error getting placement for {model_id}: {e}")
            return None
    
    def run(self, host: str = '0.0.0.0', port: int = 5001, debug: bool = False):
        """Run the BIM Viewer API server"""
        print(f"🚀 Starting BIM Viewer API on {host}:{port}")
        self.app.run(host=host, port=port, debug=debug)

# Global API instance
bim_viewer_api = BIMViewerAPI()
