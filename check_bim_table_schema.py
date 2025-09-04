#!/usr/bin/env python3
"""
Check BIM Table Schema
"""

import psycopg2
from psycopg2.extras import RealDictCursor

def check_bim_schema():
    """Check the actual BIM table schema"""
    try:
        conn = psycopg2.connect('postgresql://gis:gis@localhost:5432/gis', cursor_factory=RealDictCursor)
        cur = conn.cursor()
        
        print("🔍 Checking BIM Table Schema...")
        print("=" * 50)
        
        # Check bim_models table schema
        print("📊 bim_models table schema:")
        cur.execute("""
            SELECT column_name, data_type, is_nullable
            FROM information_schema.columns
            WHERE table_name = 'bim_models'
            ORDER BY ordinal_position
        """)
        columns = cur.fetchall()
        for col in columns:
            print(f"  - {col['column_name']}: {col['data_type']} ({'NULL' if col['is_nullable'] == 'YES' else 'NOT NULL'})")
        
        # Check actual data
        print("\n📋 Sample data from bim_models:")
        cur.execute("SELECT * FROM bim_models LIMIT 1")
        sample = cur.fetchone()
        if sample:
            for key, value in sample.items():
                print(f"  - {key}: {value}")
        
        conn.close()
        
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    check_bim_schema()
