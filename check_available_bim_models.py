#!/usr/bin/env python3
"""
Check available BIM models in the database
"""

import psycopg2
from psycopg2.extras import RealDictCursor
import os
import json

def check_available_bim_models():
    """Check what BIM models are available in the database"""
    
    database_url = os.getenv("DATABASE_URL", "postgresql://gis:gis@localhost:5432/gis")
    
    try:
        with psycopg2.connect(database_url, cursor_factory=RealDictCursor) as conn:
            with conn.cursor() as cur:
                
                print("🔍 Checking available BIM models in database...")
                print("="*60)
                
                # Get all BIM models
                cur.execute("""
                    SELECT model_id, model_name, building_name, complex_id, 
                           conversion_status, created_date, web_model_path,
                           metadata
                    FROM bim_models 
                    ORDER BY created_date DESC
                """)
                
                models = cur.fetchall()
                
                if not models:
                    print("❌ No BIM models found in database")
                    return
                
                print(f"✅ Found {len(models)} BIM model(s):")
                print("-" * 60)
                
                for i, model in enumerate(models, 1):
                    print(f"\n{i}. Model ID: {model['model_id']}")
                    print(f"   Name: {model['model_name']}")
                    print(f"   Building: {model['building_name']}")
                    print(f"   Complex ID: {model['complex_id']}")
                    print(f"   Status: {model['conversion_status']}")
                    print(f"   Created: {model['created_date']}")
                    print(f"   Web Model Path: {model['web_model_path']}")
                    
                    # Check if web model file exists
                    if model['web_model_path']:
                        import pathlib
                        web_path = pathlib.Path(model['web_model_path'])
                        if web_path.exists():
                            print(f"   ✅ Web model file exists ({web_path.stat().st_size / 1024:.1f} KB)")
                        else:
                            print(f"   ❌ Web model file missing")
                    
                    # Show metadata if available
                    if model['metadata']:
                        try:
                            metadata = json.loads(model['metadata']) if isinstance(model['metadata'], str) else model['metadata']
                            print(f"   📊 Metadata:")
                            if 'total_elements' in metadata:
                                print(f"     - Elements: {metadata['total_elements']}")
                            if 'total_floors' in metadata:
                                print(f"     - Floors: {metadata['total_floors']}")
                            if 'dimensions' in metadata:
                                dims = metadata['dimensions']
                                print(f"     - Dimensions: {dims.get('width', 0)}×{dims.get('depth', 0)}×{dims.get('height', 0)}m")
                        except Exception as e:
                            print(f"   ⚠️ Error parsing metadata: {e}")
                
                # Check for specific 1132 models
                print(f"\n🔍 Looking for 1132-related models...")
                print("-" * 60)
                
                cur.execute("""
                    SELECT model_id, model_name, building_name, complex_id, 
                           conversion_status, created_date
                    FROM bim_models 
                    WHERE model_name ILIKE '%1132%' 
                       OR building_name ILIKE '%1132%'
                       OR complex_id ILIKE '%1132%'
                    ORDER BY created_date DESC
                """)
                
                models_1132 = cur.fetchall()
                
                if models_1132:
                    print(f"✅ Found {len(models_1132)} 1132-related model(s):")
                    for model in models_1132:
                        print(f"   - {model['model_id']}: {model['model_name']} ({model['conversion_status']})")
                else:
                    print("❌ No 1132-related models found")
                
                # Check for uploaded models specifically
                print(f"\n🔍 Looking for uploaded models...")
                print("-" * 60)
                
                cur.execute("""
                    SELECT model_id, model_name, building_name, complex_id, 
                           conversion_status, created_date
                    FROM bim_models 
                    WHERE model_id LIKE 'uploaded_%'
                    ORDER BY created_date DESC
                """)
                
                uploaded_models = cur.fetchall()
                
                if uploaded_models:
                    print(f"✅ Found {len(uploaded_models)} uploaded model(s):")
                    for model in uploaded_models:
                        print(f"   - {model['model_id']}: {model['model_name']} ({model['conversion_status']})")
                else:
                    print("❌ No uploaded models found")
                
                print(f"\n" + "="*60)
                print("📋 Summary:")
                print(f"   Total models: {len(models)}")
                print(f"   1132-related: {len(models_1132)}")
                print(f"   Uploaded: {len(uploaded_models)}")
                
                # Check which models would be accessible via the context menu
                print(f"\n🎯 Context Menu Integration:")
                print("-" * 60)
                
                # Models that would work with the current context menu logic
                working_models = []
                for model in models:
                    if model['complex_id'] and model['conversion_status'] == 'completed':
                        working_models.append(model)
                
                if working_models:
                    print(f"✅ {len(working_models)} model(s) ready for context menu access:")
                    for model in working_models:
                        print(f"   - complex_{model['complex_id']} → {model['model_name']}")
                else:
                    print("❌ No models ready for context menu access")
                    print("   (Need complex_id and completed status)")
                
    except Exception as e:
        print(f"❌ Error checking BIM models: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    check_available_bim_models()
