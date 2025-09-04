#!/usr/bin/env python3
import psycopg2
import os

def quick_fix():
    print("🔧 Quick Database Fix")
    
    try:
        conn = psycopg2.connect("postgresql://gis:gis@localhost:5432/gis")
        cursor = conn.cursor()
        
        # Add missing column
        cursor.execute("""
            ALTER TABLE bim_models 
            ADD COLUMN IF NOT EXISTS last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        """)
        
        conn.commit()
        cursor.close()
        conn.close()
        
        print("✅ Database fixed!")
        print("\n🎯 NOW YOU CAN TEST:")
        print("1. Open: http://localhost:3000")
        print("2. Login: admin/admin123") 
        print("3. Click any VHE point")
        print("4. Select '3D BIM'")
        print("5. Enjoy the professional IFC.js viewer!")
        
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    quick_fix()
