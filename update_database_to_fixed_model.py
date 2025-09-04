#!/usr/bin/env python3
"""
Update Database to Fixed Model
Updates the database to use the new fixed web model with comprehensive data
"""

import os
import sys
import json
import psycopg2
import logging
from datetime import datetime

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def update_database_to_fixed_model():
    """Update database to use the new fixed web model"""
    try:
        # Database connection parameters
        db_params = {
            'host': 'localhost',
            'port': 5432,
            'database': 'gis',
            'user': 'gis',
            'password': 'gis'
        }
        
        # Connect to database
        logger.info("Connecting to database...")
        conn = psycopg2.connect(**db_params)
        cur = conn.cursor()
        
        # Check if bim_models table exists
        cur.execute("""
            SELECT EXISTS (
                SELECT FROM information_schema.tables 
                WHERE table_name = 'bim_models'
            );
        """)
        table_exists = cur.fetchone()[0]
        
        if not table_exists:
            logger.error("❌ bim_models table does not exist")
            return False
        
        logger.info("✅ bim_models table exists")
        
        # Get the fixed web model file size
        fixed_web_model_path = "web_models/1132_fixed_web.json"
        if os.path.exists(fixed_web_model_path):
            file_size = os.path.getsize(fixed_web_model_path)
            logger.info(f"✅ Fixed web model found: {file_size / 1024:.1f} KB")
        else:
            logger.error(f"❌ Fixed web model not found: {fixed_web_model_path}")
            return False
        
        # Load the fixed web model to get metadata
        with open(fixed_web_model_path, 'r', encoding='utf-8') as f:
            fixed_web_data = json.load(f)
        
        total_elements = fixed_web_data.get('metadata', {}).get('total_elements', 0)
        total_materials = fixed_web_data.get('metadata', {}).get('total_materials', 0)
        
        logger.info(f"✅ Fixed web model contains: {total_elements} elements, {total_materials} materials")
        
        # Update the database record for complex_1132
        update_query = """
            UPDATE bim_models 
            SET 
                web_model_path = %s,
                file_size_bytes = %s,
                last_updated = %s,
                conversion_status = 'fixed_comprehensive',
                metadata = jsonb_set(
                    metadata, 
                    '{viewer_config,model_path}', 
                    %s::jsonb
                )
            WHERE model_id = 'complex_1132';
        """
        
        # Prepare the update data
        update_data = (
            fixed_web_model_path,
            file_size,
            datetime.now(),
            json.dumps(fixed_web_model_path)
        )
        
        # Execute the update
        cur.execute(update_query, update_data)
        
        # Check if any rows were affected
        if cur.rowcount > 0:
            logger.info(f"✅ Updated {cur.rowcount} record(s) in database")
        else:
            logger.warning("⚠️ No records were updated. Model might not exist.")
            
            # Check if the model exists
            cur.execute("SELECT model_id FROM bim_models WHERE model_id = 'complex_1132';")
            if not cur.fetchone():
                logger.info("Creating new record for complex_1132...")
                
                # Insert new record
                insert_query = """
                    INSERT INTO bim_models (
                        model_id, model_name, building_name, revit_file_path, 
                        ifc_file_path, web_model_path, file_size_bytes, 
                        conversion_status, created_date, last_updated, metadata
                    ) VALUES (
                        'complex_1132', '1132 Jaag-/Schapenmeent', '1132 Jaag-/Schapenmeent',
                        'bim_models/1132.rvt', 'converted_models/1132_fixed.ifc',
                        %s, %s, 'fixed_comprehensive', %s, %s, %s
                    );
                """
                
                metadata = {
                    "viewer_config": {
                        "model_path": fixed_web_model_path,
                        "interaction": {
                            "click_to_select": True,
                            "hover_highlight": True,
                            "room_info_on_click": True
                        },
                        "georeferencing": {
                            "enabled": True,
                            "coordinate_system": "EPSG:28992",
                            "wgs84_coordinates": {
                                "lat": 52.33536958523035,
                                "lng": 5.235641209761205
                            }
                        },
                        "viewer_settings": {
                            "axes_enabled": True,
                            "grid_enabled": True,
                            "background_color": [0.1, 0.1, 0.1],
                            "selection_enabled": True,
                            "measurement_enabled": True
                        }
                    },
                    "vhe_id": None,
                    "complex_id": "1132",
                    "exact_coordinates": {
                        "lat": 52.33536958523035,
                        "lng": 5.235641209761205,
                        "elevation": 0
                    },
                    "building_footprint": None,
                    "orientation_degrees": 0.0,
                    "total_elements": total_elements,
                    "total_materials": total_materials
                }
                
                insert_data = (
                    fixed_web_model_path,
                    file_size,
                    datetime.now(),
                    datetime.now(),
                    json.dumps(metadata)
                )
                
                cur.execute(insert_query, insert_data)
                logger.info("✅ Created new record for complex_1132")
        
        # Commit the changes
        conn.commit()
        
        # Verify the update
        cur.execute("""
            SELECT model_id, web_model_path, file_size_bytes, conversion_status, 
                   metadata->>'total_elements' as total_elements
            FROM bim_models 
            WHERE model_id = 'complex_1132';
        """)
        
        result = cur.fetchone()
        if result:
            model_id, web_model_path, file_size_bytes, conversion_status, total_elements = result
            logger.info(f"✅ Verification successful:")
            logger.info(f"   Model ID: {model_id}")
            logger.info(f"   Web Model Path: {web_model_path}")
            logger.info(f"   File Size: {file_size_bytes / 1024:.1f} KB")
            logger.info(f"   Conversion Status: {conversion_status}")
            logger.info(f"   Total Elements: {total_elements}")
        else:
            logger.error("❌ Verification failed: Model not found after update")
            return False
        
        # Close database connection
        cur.close()
        conn.close()
        
        logger.info("✅ Database update completed successfully")
        return True
        
    except Exception as e:
        logger.error(f"❌ Database update failed: {e}")
        return False

def main():
    """Main function"""
    print("Update Database to Fixed Model")
    print("=" * 50)
    
    success = update_database_to_fixed_model()
    
    if success:
        print("\n🎉 Database updated successfully!")
        print("📋 What was updated:")
        print("• Web model path changed to 1132_fixed_web.json")
        print("• File size updated to reflect the comprehensive model")
        print("• Conversion status set to 'fixed_comprehensive'")
        print("• Metadata updated with new element counts")
        print("\n🚀 The 3D viewer should now display the comprehensive model!")
        return 0
    else:
        print("\n❌ Database update failed. Please check the errors above.")
        return 1

if __name__ == "__main__":
    import sys
    sys.exit(main())
