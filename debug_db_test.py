#!/usr/bin/env python3
"""
Debug Database Test
"""

import psycopg2
from psycopg2.extras import RealDictCursor

def test_db_connection():
    print("Testing database connection...")
    
    try:
        db_url = "postgresql://gis:gis@localhost:5432/gis"
        with psycopg2.connect(db_url, cursor_factory=RealDictCursor) as conn:
            with conn.cursor() as cur:
                
                # Test 1: Simple query
                print("Test 1: Simple query")
                cur.execute("SELECT 1 as test")
                result = cur.fetchone()
                print(f"Result: {result}")
                
                # Test 2: Check tables
                print("\nTest 2: Check BIM tables")
                cur.execute("""
                    SELECT table_name 
                    FROM information_schema.tables 
                    WHERE table_schema = 'public' 
                    AND table_name LIKE 'bim_%'
                """)
                tables = cur.fetchall()
                print(f"Found {len(tables)} BIM tables:")
                for table in tables:
                    print(f"  - {table['table_name']}")
                
                # Test 3: Check table existence
                print("\nTest 3: Check table existence")
                for table_name in ['bim_models', 'bim_rooms', 'bim_placement_verification', 'bim_conversion_logs']:
                    cur.execute(f"""
                        SELECT EXISTS (
                            SELECT FROM information_schema.tables 
                            WHERE table_schema = 'public' 
                            AND table_name = '{table_name}'
                        )
                    """)
                    result = cur.fetchone()
                    print(f"Table {table_name}: {result}")
                
                print("\n✅ Database connection test completed successfully!")
                
    except Exception as e:
        print(f"❌ Database connection test failed: {e}")

if __name__ == "__main__":
    test_db_connection()
