#!/usr/bin/env python3
"""
Fix database schema by adding missing columns
"""

import psycopg2
from psycopg2.extras import RealDictCursor
import os

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://gis:gis@localhost:5432/gis")

def fix_database_schema():
    print("🔧 Fixing Database Schema...")
    
    try:
        # Connect to database
        conn = psycopg2.connect(DATABASE_URL, cursor_factory=RealDictCursor)
        cursor = conn.cursor()
        
        # Check if last_updated column exists
        cursor.execute("""
            SELECT column_name 
            FROM information_schema.columns 
            WHERE table_name = 'bim_models' AND column_name = 'last_updated'
        """)
        
        if not cursor.fetchone():
            print("➕ Adding missing 'last_updated' column...")
            cursor.execute("""
                ALTER TABLE bim_models 
                ADD COLUMN last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            """)
            print("✅ 'last_updated' column added successfully")
        else:
            print("✅ 'last_updated' column already exists")
        
        # Check if updated_at column exists
        cursor.execute("""
            SELECT column_name 
            FROM information_schema.columns 
            WHERE table_name = 'bim_models' AND column_name = 'updated_at'
        """)
        
        if not cursor.fetchone():
            print("➕ Adding missing 'updated_at' column...")
            cursor.execute("""
                ALTER TABLE bim_models 
                ADD COLUMN updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            """)
            print("✅ 'updated_at' column added successfully")
        else:
            print("✅ 'updated_at' column already exists")
        
        # Commit changes
        conn.commit()
        
        # Show current schema
        print("\n📋 Current bim_models table schema:")
        cursor.execute("""
            SELECT column_name, data_type, is_nullable, column_default
            FROM information_schema.columns 
            WHERE table_name = 'bim_models'
            ORDER BY ordinal_position
        """)
        
        columns = cursor.fetchall()
        for col in columns:
            print(f"   {col['column_name']}: {col['data_type']} (nullable: {col['is_nullable']})")
        
        # Check if we have any data
        cursor.execute("SELECT COUNT(*) as count FROM bim_models")
        count = cursor.fetchone()['count']
        print(f"\n📊 Total BIM models in database: {count}")
        
        if count > 0:
            print("📋 Sample models:")
            cursor.execute("SELECT model_id, model_name, complex_id, conversion_status FROM bim_models LIMIT 5")
            models = cursor.fetchall()
            for model in models:
                print(f"   - {model['model_id']}: {model['model_name']} (complex: {model['complex_id']}, status: {model['conversion_status']})")
        
        cursor.close()
        conn.close()
        
        print("\n✅ Database schema fix completed!")
        
    except Exception as e:
        print(f"❌ Error fixing database schema: {e}")
        return False
    
    return True

if __name__ == "__main__":
    fix_database_schema()
