#!/usr/bin/env python3
"""
Debug BIM Integration
"""

import sys
import os
sys.path.append('server')

from bim_integration import bim_integration
import psycopg2
from psycopg2.extras import RealDictCursor

def debug_bim_integration():
    """Debug BIM integration issues"""
    print("🔍 Debugging BIM Integration...")
    print("=" * 50)
    
    # Test direct database connection
    print("📊 Testing direct database connection...")
    try:
        conn = psycopg2.connect('postgresql://gis:gis@localhost:5432/gis', cursor_factory=RealDictCursor)
        cur = conn.cursor()
        
        cur.execute("SELECT * FROM bim_models")
        models = cur.fetchall()
        print(f"   Direct DB query found {len(models)} models")
        for model in models:
            print(f"   - {model['model_id']}: {model['model_name']}")
        
        conn.close()
    except Exception as e:
        print(f"   ❌ Direct DB error: {e}")
    
    # Test BIM integration method
    print("\n🏗️ Testing BIM integration method...")
    try:
        models = bim_integration.get_all_bim_models()
        print(f"   BIM integration method found {len(models)} models")
        for model in models:
            print(f"   - {model.get('model_id')}: {model.get('model_name')}")
    except Exception as e:
        print(f"   ❌ BIM integration error: {e}")
    
    # Test BIM integration instance
    print("\n🔧 Testing BIM integration instance...")
    try:
        print(f"   Database URL: {bim_integration.database_url}")
        print(f"   BIM integration object: {bim_integration}")
    except Exception as e:
        print(f"   ❌ Instance error: {e}")

if __name__ == "__main__":
    debug_bim_integration()
