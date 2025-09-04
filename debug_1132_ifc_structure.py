#!/usr/bin/env python3
"""
Debug script to examine the structure of 1132.ifc file
"""

import ifcopenshell
from pathlib import Path
from collections import Counter

def examine_ifc_structure():
    """Examine the structure of the 1132.ifc file"""
    
    ifc_path = Path("sample_data/1132.ifc")
    
    if not ifc_path.exists():
        print(f"IFC file not found: {ifc_path}")
        return
    
    print(f"Examining IFC file: {ifc_path}")
    print(f"File size: {ifc_path.stat().st_size / (1024*1024):.2f} MB")
    print("="*60)
    
    try:
        # Open the IFC file
        ifc_model = ifcopenshell.open(str(ifc_path))
        
        # Count all entity types
        entity_types = Counter()
        total_entities = 0
        
        print("Scanning entities...")
        for entity in ifc_model:
            total_entities += 1
            entity_type = entity.is_a()
            entity_types[entity_type] += 1
            
            # Show first few entities for debugging
            if total_entities <= 10:
                print(f"  {total_entities}: {entity_type}")
                if hasattr(entity, 'Name') and entity.Name:
                    print(f"    Name: {entity.Name}")
                if hasattr(entity, 'GlobalId'):
                    print(f"    GlobalId: {entity.GlobalId}")
        
        print(f"\nTotal entities found: {total_entities}")
        print("\nEntity type distribution (top 20):")
        print("-" * 40)
        
        for entity_type, count in entity_types.most_common(20):
            print(f"{entity_type}: {count}")
        
        # Check for specific important entities
        print("\nChecking for specific entities:")
        print("-" * 40)
        
        important_entities = [
            "IfcProject", "IfcBuilding", "IfcSite", "IfcBuildingStorey",
            "IfcWall", "IfcSlab", "IfcBeam", "IfcColumn", "IfcWindow", "IfcDoor",
            "IfcRoof", "IfcStair", "IfcRamp", "IfcFurnishingElement"
        ]
        
        for entity_type in important_entities:
            count = entity_types.get(entity_type, 0)
            print(f"{entity_type}: {count}")
        
        # Look for any building-related entities
        print("\nAll entities containing 'Building':")
        print("-" * 40)
        building_entities = [et for et in entity_types.keys() if 'Building' in et]
        for entity_type in building_entities:
            print(f"{entity_type}: {entity_types[entity_type]}")
        
        # Look for any project-related entities
        print("\nAll entities containing 'Project':")
        print("-" * 40)
        project_entities = [et for et in entity_types.keys() if 'Project' in et]
        for entity_type in project_entities:
            print(f"{entity_type}: {entity_types[entity_type]}")
        
        # Check if this might be a different type of IFC file
        print("\nChecking for alternative structure indicators:")
        print("-" * 40)
        
        # Look for spatial structure
        spatial_entities = [et for et in entity_types.keys() if any(word in et for word in ['Site', 'Building', 'Storey', 'Space'])]
        print(f"Spatial entities found: {len(spatial_entities)}")
        for entity_type in spatial_entities:
            print(f"  {entity_type}: {entity_types[entity_type]}")
        
        # Look for building elements
        element_entities = [et for et in entity_types.keys() if 'Element' in et]
        print(f"\nBuilding element entities found: {len(element_entities)}")
        for entity_type in element_entities:
            print(f"  {entity_type}: {entity_types[entity_type]}")
        
        print("\n" + "="*60)
        print("Analysis complete!")
        
    except Exception as e:
        print(f"Error examining IFC file: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    examine_ifc_structure()
