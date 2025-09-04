#!/usr/bin/env python3
"""
Update database to use detailed geometry file
"""

import psycopg2
import os

def update_detailed_geometry_path():
    print("🔄 Updating database to use detailed geometry file")
    print("=" * 50)
    
    # Database connection
    db_url = os.getenv("DATABASE_URL", "postgresql://gis:gis@localhost:5432/gis")
    
    try:
        conn = psycopg2.connect(db_url)
        cursor = conn.cursor()
        
        # Update the web_model_path for complex_1132
        update_query = """
        UPDATE bim_models 
        SET web_model_path = 'web_models/1132_detailed_geometry.json',
            last_updated = NOW()
        WHERE model_id = 'complex_1132'
        """
        
        cursor.execute(update_query)
        conn.commit()
        
        # Verify the update
        select_query = """
        SELECT model_id, web_model_path, last_updated 
        FROM bim_models 
        WHERE model_id = 'complex_1132'
        """
        
        cursor.execute(select_query)
        result = cursor.fetchone()
        
        if result:
            model_id, web_model_path, last_updated = result
            print(f"✅ Updated database record:")
            print(f"   - Model ID: {model_id}")
            print(f"   - Web Model Path: {web_model_path}")
            print(f"   - Last Updated: {last_updated}")
        else:
            print("❌ No record found for complex_1132")
        
        cursor.close()
        conn.close()
        
        print("\n✅ Database updated successfully!")
        print("🔄 The API will now use the detailed geometry file")
        
    except Exception as e:
        print(f"❌ Error updating database: {e}")

if __name__ == "__main__":
    update_detailed_geometry_path()
