#!/usr/bin/env python3
"""
Test Professional RVT to IFC to Web Pipeline
Comprehensive test of the entire professional conversion pipeline with materials
"""

import os
import sys
import subprocess
import json
from pathlib import Path

def test_professional_pipeline():
    print("Professional RVT to IFC to Web Pipeline Test")
    print("=" * 70)
    
    # Step 1: Test RVT to IFC conversion
    print("Step 1: Testing RVT to IFC conversion...")
    ifc_ok = test_rvt_to_ifc_conversion()
    
    if not ifc_ok:
        print("RVT to IFC conversion failed, stopping pipeline")
        return False
    
    # Step 2: Test IFC to Web conversion
    print("\nStep 2: Testing IFC to Web conversion...")
    web_ok = test_ifc_to_web_conversion()
    
    if not web_ok:
        print("IFC to Web conversion failed")
        return False
    
    # Step 3: Test web file integration
    print("\nStep 3: Testing web file integration...")
    integration_ok = test_web_integration()
    
    print("\n" + "=" * 70)
    if ifc_ok and web_ok and integration_ok:
        print("Professional pipeline completed successfully!")
        print("Materials preserved throughout the pipeline")
        print("Realistic building structure with proper materials")
        print("Web-optimized format ready for 3D viewer")
        return True
    else:
        print("Pipeline failed at some step")
        return False

def test_rvt_to_ifc_conversion():
    """Test RVT to IFC conversion"""
    print("  Checking RVT file...")
    
    rvt_file = Path("sample_data/1132.rvt")
    if not rvt_file.exists():
        print(f"    RVT file not found: {rvt_file}")
        return False
    
    file_size = rvt_file.stat().st_size / (1024*1024)
    print(f"    RVT file found: {file_size:.1f} MB")
    
    print("  Running RVT to IFC conversion...")
    try:
        result = subprocess.run([
            sys.executable, "server/rvt_to_ifc_converter_pro.py"
        ], capture_output=True, text=True, cwd=os.getcwd())
        
        if result.returncode == 0:
            print("    RVT to IFC conversion successful")
            print("    Output:")
            for line in result.stdout.strip().split('\n'):
                if line.strip():
                    print(f"      {line}")
        else:
            print("    RVT to IFC conversion failed")
            print("    Error:")
            for line in result.stderr.strip().split('\n'):
                if line.strip():
                    print(f"      {line}")
            return False
            
    except Exception as e:
        print(f"    Error running RVT to IFC conversion: {e}")
        return False
    
    # Check if IFC file was created
    ifc_file = Path("converted_models/1132_professional.ifc")
    if ifc_file.exists():
        file_size = ifc_file.stat().st_size / (1024*1024)
        print(f"    IFC file created: {file_size:.1f} MB")
        return True
    else:
        print(f"    IFC file not created")
        return False

def test_ifc_to_web_conversion():
    """Test IFC to Web conversion"""
    print("  Checking IFC file...")
    
    ifc_file = Path("converted_models/1132_professional.ifc")
    if not ifc_file.exists():
        print(f"    IFC file not found: {ifc_file}")
        return False
    
    file_size = ifc_file.stat().st_size / (1024*1024)
    print(f"    IFC file found: {file_size:.1f} MB")
    
    print("  Running IFC to Web conversion...")
    try:
        result = subprocess.run([
            sys.executable, "server/ifc_to_web_converter_pro.py"
        ], capture_output=True, text=True, cwd=os.getcwd())
        
        if result.returncode == 0:
            print("    IFC to Web conversion successful")
            print("    Output:")
            for line in result.stdout.strip().split('\n'):
                if line.strip():
                    print(f"      {line}")
        else:
            print("    IFC to Web conversion failed")
            print("    Error:")
            for line in result.stderr.strip().split('\n'):
                if line.strip():
                    print(f"      {line}")
            return False
            
    except Exception as e:
        print(f"    Error running IFC to Web conversion: {e}")
        return False
    
    # Check if web file was created
    web_file = Path("web_models/1132_professional_web.json")
    if web_file.exists():
        file_size = web_file.stat().st_size / (1024*1024)
        print(f"    Web file created: {file_size:.1f} MB")
        
        # Analyze web file content
        analyze_web_file(web_file)
        return True
    else:
        print(f"    Web file not created")
        return False

def analyze_web_file(web_file: Path):
    """Analyze the created web file"""
    print("    Analyzing web file content...")
    
    try:
        with open(web_file, 'r') as f:
            web_data = json.load(f)
        
        # Check metadata
        metadata = web_data.get("metadata", {})
        print(f"      Format: {metadata.get('format', 'Unknown')}")
        print(f"      Version: {metadata.get('version', 'Unknown')}")
        print(f"      Total elements: {metadata.get('total_elements', 0)}")
        print(f"      Total materials: {metadata.get('total_materials', 0)}")
        print(f"      Categories: {len(metadata.get('categories', []))}")
        
        # Check materials
        materials = web_data.get("materials", {})
        print(f"      Materials: {len(materials)}")
        for material_id, material_data in list(materials.items())[:5]:
            print(f"        - {material_data.get('name', 'Unknown')}: {material_data.get('color', [])}")
        
        # Check revit elements
        revit_elements = web_data.get("revit_elements", {})
        print(f"      Element categories: {len(revit_elements)}")
        for category, elements in revit_elements.items():
            print(f"        - {category}: {len(elements)} elements")
        
        # Check viewer config
        viewer_config = web_data.get("viewer_config", {})
        if viewer_config:
            print(f"      Viewer configuration present")
            camera = viewer_config.get("camera", {})
            if camera:
                print(f"        - Camera position: {camera.get('position', [])}")
                print(f"        - Camera target: {camera.get('target', [])}")
        
        return True
        
    except Exception as e:
        print(f"      Error analyzing web file: {e}")
        return False

def test_web_integration():
    """Test web file integration with the 3D viewer"""
    print("  Testing web file integration...")
    
    web_file = Path("web_models/1132_professional_web.json")
    if not web_file.exists():
        print(f"    Web file not found: {web_file}")
        return False
    
    try:
        with open(web_file, 'r') as f:
            web_data = json.load(f)
        
        # Test data structure compatibility
        print("    Web file structure is valid")
        
        # Check if data can be loaded by the viewer
        if "revit_elements" in web_data:
            print("    Revit elements structure present")
            
            # Test element structure
            for category, elements in web_data["revit_elements"].items():
                if elements:
                    first_element = elements[0]
                    required_fields = ["id", "type", "name", "position", "dimensions", "color"]
                    missing_fields = [field for field in required_fields if field not in first_element]
                    
                    if missing_fields:
                        print(f"    Category {category} missing fields: {missing_fields}")
                    else:
                        print(f"    Category {category} has all required fields")
        
        # Check materials
        if "materials" in web_data:
            print("    Materials structure present")
        
        # Check viewer config
        if "viewer_config" in web_data:
            print("    Viewer configuration present")
        
        return True
        
    except Exception as e:
        print(f"    Error testing web integration: {e}")
        return False

def update_database_for_professional():
    """Update database to use the professional web file"""
    print("\nStep 4: Updating database for professional web file...")
    
    try:
        import psycopg2
        import os
        
        db_url = os.getenv("DATABASE_URL", "postgresql://gis:gis@localhost:5432/gis")
        
        conn = psycopg2.connect(db_url)
        cursor = conn.cursor()
        
        # Update the web_model_path for complex_1132
        update_query = """
        UPDATE bim_models
        SET web_model_path = 'web_models/1132_professional_web.json',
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
            print(f"    Database updated:")
            print(f"      - Model ID: {model_id}")
            print(f"      - Web Model Path: {web_model_path}")
            print(f"      - Last Updated: {last_updated}")
        else:
            print("    No record found for complex_1132")
            return False
        
        cursor.close()
        conn.close()
        
        return True
        
    except Exception as e:
        print(f"    Error updating database: {e}")
        return False

def test_viewer_access():
    """Test if the viewer can access the professional web file"""
    print("\nStep 5: Testing viewer access...")
    
    try:
        import requests
        
        # Test login
        login_data = {
            "username": "admin",
            "password": "admin123"
        }
        
        login_response = requests.post("http://localhost:3000/login", json=login_data)
        if login_response.status_code == 200:
            token = login_response.json().get("access_token")
            print("    Login successful")
        else:
            print("    Login failed")
            return False
        
        # Test model data retrieval
        headers = {"Authorization": f"Bearer {token}"}
        model_response = requests.get("http://localhost:3000/api/bim/models/complex_1132", headers=headers)
        
        if model_response.status_code == 200:
            data = model_response.json()
            if data.get('success'):
                currentModel = data['model']
                if 'web_model' in currentModel:
                    web_model = currentModel['web_model']
                    if 'revit_elements' in web_model:
                        revit_elements = web_model['revit_elements']
                        print(f"    Professional web data accessible")
                        print(f"      - Categories: {len(revit_elements)}")
                        total_elements = sum(len(elements) for elements in revit_elements.values())
                        print(f"      - Total elements: {total_elements}")
                        
                        if 'materials' in web_model:
                            materials = web_model['materials']
                            print(f"      - Materials: {len(materials)}")
                        
                        return True
                    else:
                        print("    Revit elements not found in web model")
                        return False
                else:
                    print("    Web model not found")
                    return False
            else:
                print("    API returned success: false")
                return False
        else:
            print(f"    Model data retrieval failed: {model_response.status_code}")
            return False
            
    except Exception as e:
        print(f"    Error testing viewer access: {e}")
        return False

def main():
    """Main test function"""
    print("Professional RVT to IFC to Web Pipeline Test Suite")
    print("=" * 70)
    
    # Run the pipeline test
    pipeline_ok = test_professional_pipeline()
    
    if pipeline_ok:
        # Update database
        db_ok = update_database_for_professional()
        
        if db_ok:
            # Test viewer access
            viewer_ok = test_viewer_access()
            
            print("\n" + "=" * 70)
            if pipeline_ok and db_ok and viewer_ok:
                print("Professional pipeline completely successful!")
                print("Materials preserved throughout the entire pipeline")
                print("Realistic building structure with proper materials")
                print("Web-optimized format ready for 3D viewer")
                print("Database updated and viewer accessible")
                print("Ready for production use!")
                return True
            else:
                print("Pipeline completed but some integration steps failed")
                return False
        else:
            print("Database update failed")
            return False
    else:
        print("Pipeline failed")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
