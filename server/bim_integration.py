#!/usr/bin/env python3
"""
BIM Integration Module for GIS Portal
Handles VHE-BIM data linkage and 3D model management
"""

import os
import json
import psycopg2
from psycopg2.extras import RealDictCursor
from typing import Dict, List, Optional, Any
from datetime import datetime
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class BIMIntegration:
    def __init__(self, database_url: str = None):
        """Initialize BIM integration with database connection"""
        self.database_url = database_url or os.getenv("DATABASE_URL", "postgresql://gis:gis@localhost:5432/gis")
        self.setup_database_schema()
    
    def setup_database_schema(self):
        """Create BIM-related database tables if they don't exist"""
        try:
            with psycopg2.connect(self.database_url, cursor_factory=RealDictCursor) as conn:
                with conn.cursor() as cur:
                    
                    # Create VHE-BIM mapping table
                    cur.execute("""
                        CREATE TABLE IF NOT EXISTS vhe_bim_mapping (
                            vhe_id VARCHAR(50) PRIMARY KEY,
                            bim_model_id VARCHAR(100),
                            room_id VARCHAR(100),
                            floor_level INTEGER,
                            room_name VARCHAR(200),
                            room_type VARCHAR(100),
                            area_sqm DECIMAL(10,2),
                            volume_cubic_m DECIMAL(10,2),
                            bim_file_path VARCHAR(500),
                            gltf_file_path VARCHAR(500),
                            last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                        )
                    """)
                    
                    # Create document association table
                    cur.execute("""
                        CREATE TABLE IF NOT EXISTS vhe_documents (
                            id SERIAL PRIMARY KEY,
                            vhe_id VARCHAR(50) REFERENCES vhe_bim_mapping(vhe_id),
                            document_type VARCHAR(50),
                            file_path VARCHAR(500),
                            file_name VARCHAR(200),
                            file_size BIGINT,
                            mime_type VARCHAR(100),
                            upload_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                            description TEXT,
                            metadata JSONB
                        )
                    """)
                    
                    # Create BIM model registry
                    cur.execute("""
                        CREATE TABLE IF NOT EXISTS bim_models (
                            model_id VARCHAR(100) PRIMARY KEY,
                            model_name VARCHAR(200),
                            building_name VARCHAR(200),
                            revit_file_path VARCHAR(500),
                            ifc_file_path VARCHAR(500),
                            gltf_file_path VARCHAR(500),
                            total_rooms INTEGER,
                            total_floors INTEGER,
                            model_version VARCHAR(50),
                            created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                            last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                            metadata JSONB
                        )
                    """)
                    
                    # Create spatial indexes for performance
                    cur.execute("""
                        CREATE INDEX IF NOT EXISTS idx_vhe_bim_vhe_id 
                        ON vhe_bim_mapping(vhe_id)
                    """)
                    
                    cur.execute("""
                        CREATE INDEX IF NOT EXISTS idx_vhe_documents_vhe_id 
                        ON vhe_documents(vhe_id)
                    """)
                    
                    conn.commit()
                    logger.info("✅ BIM database schema created successfully")
                    
        except Exception as e:
            logger.error(f"❌ Error setting up BIM database schema: {e}")
            raise
    
    def link_vhe_to_bim(self, vhe_id: str, room_data: Dict[str, Any]) -> bool:
        """Link VHE record to BIM room data"""
        try:
            with psycopg2.connect(self.database_url, cursor_factory=RealDictCursor) as conn:
                with conn.cursor() as cur:
                    
                    # Insert or update VHE-BIM mapping
                    cur.execute("""
                        INSERT INTO vhe_bim_mapping (
                            vhe_id, bim_model_id, room_id, floor_level, 
                            room_name, room_type, area_sqm, volume_cubic_m,
                            bim_file_path, gltf_file_path
                        ) VALUES (
                            %s, %s, %s, %s, %s, %s, %s, %s, %s, %s
                        ) ON CONFLICT (vhe_id) 
                        DO UPDATE SET
                            bim_model_id = EXCLUDED.bim_model_id,
                            room_id = EXCLUDED.room_id,
                            floor_level = EXCLUDED.floor_level,
                            room_name = EXCLUDED.room_name,
                            room_type = EXCLUDED.room_type,
                            area_sqm = EXCLUDED.area_sqm,
                            volume_cubic_m = EXCLUDED.volume_cubic_m,
                            bim_file_path = EXCLUDED.bim_file_path,
                            gltf_file_path = EXCLUDED.gltf_file_path,
                            last_updated = CURRENT_TIMESTAMP
                    """, (
                        vhe_id,
                        room_data.get('bim_model_id'),
                        room_data.get('room_id'),
                        room_data.get('floor_level'),
                        room_data.get('room_name'),
                        room_data.get('room_type'),
                        room_data.get('area_sqm'),
                        room_data.get('volume_cubic_m'),
                        room_data.get('bim_file_path'),
                        room_data.get('gltf_file_path')
                    ))
                    
                    conn.commit()
                    logger.info(f"✅ Linked VHE {vhe_id} to BIM room {room_data.get('room_id')}")
                    return True
                    
        except Exception as e:
            logger.error(f"❌ Error linking VHE to BIM: {e}")
            return False
    
    def get_bim_data_for_vhe(self, vhe_id: str) -> Optional[Dict[str, Any]]:
        """Get BIM data for a specific VHE_ID"""
        try:
            with psycopg2.connect(self.database_url, cursor_factory=RealDictCursor) as conn:
                with conn.cursor() as cur:
                    
                    cur.execute("""
                        SELECT * FROM vhe_bim_mapping 
                        WHERE vhe_id = %s
                    """, (vhe_id,))
                    
                    result = cur.fetchone()
                    return dict(result) if result else None
                    
        except Exception as e:
            logger.error(f"❌ Error getting BIM data for VHE {vhe_id}: {e}")
            return None
    
    def get_documents_for_vhe(self, vhe_id: str) -> List[Dict[str, Any]]:
        """Get all documents associated with a VHE_ID"""
        try:
            with psycopg2.connect(self.database_url, cursor_factory=RealDictCursor) as conn:
                with conn.cursor() as cur:
                    
                    cur.execute("""
                        SELECT * FROM vhe_documents 
                        WHERE vhe_id = %s 
                        ORDER BY upload_date DESC
                    """, (vhe_id,))
                    
                    results = cur.fetchall()
                    return [dict(row) for row in results]
                    
        except Exception as e:
            logger.error(f"❌ Error getting documents for VHE {vhe_id}: {e}")
            return []
    
    def upload_document(self, vhe_id: str, file_path: str, document_type: str, 
                       description: str = None, metadata: Dict = None) -> bool:
        """Upload document associated with VHE_ID"""
        try:
            if not os.path.exists(file_path):
                logger.error(f"❌ File not found: {file_path}")
                return False
            
            file_name = os.path.basename(file_path)
            file_size = os.path.getsize(file_path)
            mime_type = self._get_mime_type(file_name)
            
            with psycopg2.connect(self.database_url, cursor_factory=RealDictCursor) as conn:
                with conn.cursor() as cur:
                    
                    cur.execute("""
                        INSERT INTO vhe_documents (
                            vhe_id, document_type, file_path, file_name,
                            file_size, mime_type, description, metadata
                        ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                    """, (
                        vhe_id, document_type, file_path, file_name,
                        file_size, mime_type, description, 
                        json.dumps(metadata) if metadata else None
                    ))
                    
                    conn.commit()
                    logger.info(f"✅ Uploaded document {file_name} for VHE {vhe_id}")
                    return True
                    
        except Exception as e:
            logger.error(f"❌ Error uploading document: {e}")
            return False
    
    def register_bim_model(self, model_data: Dict[str, Any]) -> bool:
        """Register a new BIM model in the system"""
        try:
            with psycopg2.connect(self.database_url, cursor_factory=RealDictCursor) as conn:
                with conn.cursor() as cur:
                    
                    cur.execute("""
                        INSERT INTO bim_models (
                            model_id, model_name, building_name, revit_file_path,
                            ifc_file_path, gltf_file_path, total_rooms, total_floors,
                            model_version, metadata
                        ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                        ON CONFLICT (model_id) 
                        DO UPDATE SET
                            model_name = EXCLUDED.model_name,
                            building_name = EXCLUDED.building_name,
                            revit_file_path = EXCLUDED.revit_file_path,
                            ifc_file_path = EXCLUDED.ifc_file_path,
                            gltf_file_path = EXCLUDED.gltf_file_path,
                            total_rooms = EXCLUDED.total_rooms,
                            total_floors = EXCLUDED.total_floors,
                            model_version = EXCLUDED.model_version,
                            metadata = EXCLUDED.metadata,
                            last_updated = CURRENT_TIMESTAMP
                    """, (
                        model_data.get('model_id'),
                        model_data.get('model_name'),
                        model_data.get('building_name'),
                        model_data.get('revit_file_path'),
                        model_data.get('ifc_file_path'),
                        model_data.get('gltf_file_path'),
                        model_data.get('total_rooms'),
                        model_data.get('total_floors'),
                        model_data.get('model_version'),
                        json.dumps(model_data.get('metadata', {}))
                    ))
                    
                    conn.commit()
                    logger.info(f"✅ Registered BIM model: {model_data.get('model_name')}")
                    return True
                    
        except Exception as e:
            logger.error(f"❌ Error registering BIM model: {e}")
            return False
    
    def get_all_bim_models(self) -> List[Dict[str, Any]]:
        """Get all registered BIM models"""
        try:
            with psycopg2.connect(self.database_url, cursor_factory=RealDictCursor) as conn:
                with conn.cursor() as cur:
                    
                    cur.execute("""
                        SELECT * FROM bim_models 
                        ORDER BY updated_at DESC
                    """)
                    
                    results = cur.fetchall()
                    return [dict(row) for row in results]
                    
        except Exception as e:
            logger.error(f"❌ Error getting BIM models: {e}")
            return []
    
    def get_vhe_with_bim_data(self) -> List[Dict[str, Any]]:
        """Get all VHE records that have BIM data"""
        try:
            with psycopg2.connect(self.database_url, cursor_factory=RealDictCursor) as conn:
                with conn.cursor() as cur:
                    
                    cur.execute("""
                        SELECT vbm.*, vd.document_count
                        FROM vhe_bim_mapping vbm
                        LEFT JOIN (
                            SELECT vhe_id, COUNT(*) as document_count 
                            FROM vhe_documents 
                            GROUP BY vhe_id
                        ) vd ON vbm.vhe_id = vd.vhe_id
                        ORDER BY vbm.last_updated DESC
                    """)
                    
                    results = cur.fetchall()
                    return [dict(row) for row in results]
                    
        except Exception as e:
            logger.error(f"❌ Error getting VHE with BIM data: {e}")
            return []
    
    def _get_mime_type(self, file_name: str) -> str:
        """Get MIME type based on file extension"""
        ext = os.path.splitext(file_name)[1].lower()
        mime_types = {
            '.pdf': 'application/pdf',
            '.dwg': 'application/acad',
            '.rvt': 'application/octet-stream',
            '.ifc': 'application/ifc',
            '.gltf': 'model/gltf+json',
            '.glb': 'model/gltf-binary',
            '.jpg': 'image/jpeg',
            '.jpeg': 'image/jpeg',
            '.png': 'image/png',
            '.tiff': 'image/tiff',
            '.doc': 'application/msword',
            '.docx': 'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
            '.xls': 'application/vnd.ms-excel',
            '.xlsx': 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        }
        return mime_types.get(ext, 'application/octet-stream')

# Global BIM integration instance
bim_integration = BIMIntegration()

def test_bim_integration():
    """Test the BIM integration functionality"""
    print("🧪 Testing BIM Integration")
    print("=" * 50)
    
    # Test database schema
    print("📊 Testing database schema...")
    bim_integration.setup_database_schema()
    
    # Test BIM model registration
    print("\n🏗️ Testing BIM model registration...")
    test_model = {
        'model_id': 'test_building_001',
        'model_name': 'Test Building',
        'building_name': 'Almere Test Building',
        'revit_file_path': '/path/to/test.rvt',
        'ifc_file_path': '/path/to/test.ifc',
        'gltf_file_path': '/path/to/test.gltf',
        'total_rooms': 50,
        'total_floors': 3,
        'model_version': '1.0',
        'metadata': {'architect': 'Test Architect', 'year': 2024}
    }
    
    success = bim_integration.register_bim_model(test_model)
    print(f"   Model registration: {'✅ Success' if success else '❌ Failed'}")
    
    # Test VHE-BIM linking
    print("\n🔗 Testing VHE-BIM linking...")
    test_room_data = {
        'bim_model_id': 'test_building_001',
        'room_id': 'room_001',
        'floor_level': 1,
        'room_name': 'Test Room',
        'room_type': 'Office',
        'area_sqm': 25.5,
        'volume_cubic_m': 76.5,
        'bim_file_path': '/path/to/room.bim',
        'gltf_file_path': '/path/to/room.gltf'
    }
    
    success = bim_integration.link_vhe_to_bim('test_vhe_001', test_room_data)
    print(f"   VHE-BIM linking: {'✅ Success' if success else '❌ Failed'}")
    
    # Test data retrieval
    print("\n📋 Testing data retrieval...")
    bim_data = bim_integration.get_bim_data_for_vhe('test_vhe_001')
    print(f"   BIM data retrieval: {'✅ Success' if bim_data else '❌ Failed'}")
    
    models = bim_integration.get_all_bim_models()
    print(f"   Models found: {len(models)}")
    
    vhe_with_bim = bim_integration.get_vhe_with_bim_data()
    print(f"   VHE with BIM data: {len(vhe_with_bim)}")
    
    print("\n✅ BIM Integration test completed!")

if __name__ == "__main__":
    test_bim_integration()
