#!/usr/bin/env python3
"""
Debug the validation step specifically
"""

import ifcopenshell
from pathlib import Path
import sys
sys.path.append('server')
from ifc_upload_processor import IFCUploadProcessor

def debug_validation():
    """Debug the validation step"""
    
    ifc_path = Path("sample_data/1132.ifc")
    processor = IFCUploadProcessor()
    
    print(f"Debugging validation for: {ifc_path}")
    print("="*60)
    
    try:
        # Try to open with IfcOpenShell
        print("Opening IFC file...")
        ifc_model = ifcopenshell.open(str(ifc_path))
        print("✅ IFC file opened successfully")
        
        # Check if it has basic IFC structure by iterating through entities
        entity_count = 0
        has_project = False
        has_building = False
        
        print("\nScanning entities for Project and Building...")
        for entity in ifc_model:
            entity_count += 1
            entity_type = entity.is_a()
            
            if entity_type == "IfcProject":
                has_project = True
                print(f"  ✅ Found IfcProject at entity {entity_count}")
                if hasattr(entity, 'Name') and entity.Name:
                    print(f"    Project Name: {entity.Name}")
            
            elif entity_type == "IfcBuilding":
                has_building = True
                print(f"  ✅ Found IfcBuilding at entity {entity_count}")
                if hasattr(entity, 'Name') and entity.Name:
                    print(f"    Building Name: {entity.Name}")
            
            # Check if we found both required entities
            if has_project and has_building:
                print(f"  ✅ Both required entities found by entity {entity_count}")
                break
            
            # Show progress every 1000 entities
            if entity_count % 1000 == 0:
                print(f"  Scanned {entity_count} entities...")
            
            # Limit iteration to first 10000 entities for performance
            if entity_count > 10000:
                print(f"  ⚠️ Reached limit of {entity_count} entities")
                break
        
        print(f"\nValidation Results:")
        print(f"  Total entities scanned: {entity_count}")
        print(f"  Has Project: {has_project}")
        print(f"  Has Building: {has_building}")
        
        if has_project and has_building:
            print("  ✅ Validation would pass")
        else:
            print("  ❌ Validation would fail")
            
            # Let's search more thoroughly
            if not has_project or not has_building:
                print("\nSearching more thoroughly...")
                project_found = False
                building_found = False
                
                for entity in ifc_model:
                    if entity.is_a("IfcProject") and not project_found:
                        project_found = True
                        print(f"  Found IfcProject: {entity}")
                    elif entity.is_a("IfcBuilding") and not building_found:
                        building_found = True
                        print(f"  Found IfcBuilding: {entity}")
                    
                    if project_found and building_found:
                        break
        
    except Exception as e:
        print(f"❌ Error during validation: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    debug_validation()
