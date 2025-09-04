#!/usr/bin/env python3
"""
Check BIM Database Status
"""

import psycopg2
from psycopg2.extras import RealDictCursor
import os

def check_bim_database():
    """Check BIM database tables and data"""
    try:
        conn = psycopg2.connect('postgresql://gis:gis@localhost:5432/gis', cursor_factory=RealDictCursor)
        cur = conn.cursor()
        
        print("🔍 Checking BIM Database...")
        print("=" * 50)
        
        # Check if tables exist
        cur.execute("""
            SELECT table_name 
            FROM information_schema.tables 
            WHERE table_schema = 'public' 
            AND table_name IN ('bim_models', 'vhe_bim_mapping', 'vhe_documents')
        """)
        tables = cur.fetchall()
        print(f"📊 BIM Tables found: {len(tables)}")
        for table in tables:
            print(f"  - {table['table_name']}")
        
        # Check bim_models table
        print("\n🏗️ BIM Models:")
        cur.execute("SELECT COUNT(*) as count FROM bim_models")
        count = cur.fetchone()
        print(f"  Total models: {count['count']}")
        
        if count['count'] > 0:
            cur.execute("SELECT model_id, model_name, building_name FROM bim_models")
            models = cur.fetchall()
            for model in models:
                print(f"  - {model['model_id']}: {model['model_name']} ({model['building_name']})")
        
        # Check vhe_bim_mapping table
        print("\n🔗 VHE-BIM Mappings:")
        cur.execute("SELECT COUNT(*) as count FROM vhe_bim_mapping")
        count = cur.fetchone()
        print(f"  Total mappings: {count['count']}")
        
        # Check vhe_documents table
        print("\n📄 VHE Documents:")
        cur.execute("SELECT COUNT(*) as count FROM vhe_documents")
        count = cur.fetchone()
        print(f"  Total documents: {count['count']}")
        
        conn.close()
        
    except Exception as e:
        print(f"❌ Error checking database: {e}")

if __name__ == "__main__":
    check_bim_database()
