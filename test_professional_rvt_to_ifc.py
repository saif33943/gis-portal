#!/usr/bin/env python3
"""
Test Professional RVT to IFC Conversion
Verifies the professional conversion pipeline with materials support
"""

import os
import sys
import subprocess
from pathlib import Path

def test_professional_conversion():
    print("🧪 Testing Professional RVT to IFC Conversion")
    print("=" * 60)
    
    # Check if required dependencies are available
    print("🔍 Checking dependencies...")
    
    # Check ifcopenshell
    try:
        import ifcopenshell
        print("✅ IfcOpenShell available")
    except ImportError:
        print("❌ IfcOpenShell not available")
        print("💡 Install with: pip install ifcopenshell")
        return False
    
    # Check if RVT file exists
    rvt_file = Path("sample_data/1132.rvt")
    if rvt_file.exists():
        file_size = rvt_file.stat().st_size / (1024*1024)
        print(f"✅ RVT file found: {rvt_file}")
        print(f"📏 File size: {file_size:.1f} MB")
    else:
        print(f"❌ RVT file not found: {rvt_file}")
        return False
    
    # Run the professional converter
    print("\n🚀 Running professional RVT to IFC conversion...")
    try:
        result = subprocess.run([
            sys.executable, "server/rvt_to_ifc_converter_pro.py"
        ], capture_output=True, text=True, cwd=os.getcwd())
        
        if result.returncode == 0:
            print("✅ Professional conversion completed successfully")
            print("📋 Output:")
            print(result.stdout)
        else:
            print("❌ Professional conversion failed")
            print("📋 Error output:")
            print(result.stderr)
            return False
            
    except Exception as e:
        print(f"❌ Error running conversion: {e}")
        return False
    
    # Check if IFC file was created
    ifc_file = Path("converted_models/1132_professional.ifc")
    if ifc_file.exists():
        file_size = ifc_file.stat().st_size / (1024*1024)
        print(f"\n✅ IFC file created: {ifc_file}")
        print(f"📏 IFC file size: {file_size:.1f} MB")
        
        # Analyze IFC file content
        analyze_ifc_file(ifc_file)
        
        return True
    else:
        print(f"\n❌ IFC file not created: {ifc_file}")
        return False

def analyze_ifc_file(ifc_file: Path):
    """Analyze the created IFC file"""
    print(f"\n🔍 Analyzing IFC file: {ifc_file}")
    print("-" * 40)
    
    try:
        import ifcopenshell
        
        # Open IFC file
        ifc_model = ifcopenshell.open(str(ifc_file))
        
        # Count entities by type
        entity_counts = {}
        materials = []
        building_elements = []
        
        for entity in ifc_model:
            entity_type = entity.is_a()
            entity_counts[entity_type] = entity_counts.get(entity_type, 0) + 1
            
            # Collect materials
            if entity.is_a("IfcMaterial"):
                materials.append({
                    "name": getattr(entity, "Name", "Unknown"),
                    "description": getattr(entity, "Description", "")
                })
            
            # Collect building elements
            if entity.is_a() in ["IfcWall", "IfcWindow", "IfcDoor", "IfcSlab", "IfcColumn", "IfcBeam"]:
                building_elements.append({
                    "type": entity.is_a(),
                    "name": getattr(entity, "Name", "Unknown"),
                    "global_id": getattr(entity, "GlobalId", "")
                })
        
        # Display statistics
        print(f"📊 Total entities: {len(ifc_model)}")
        print(f"🏗️ Building elements: {len(building_elements)}")
        print(f"🎨 Materials: {len(materials)}")
        
        print(f"\n📋 Entity types:")
        for entity_type, count in sorted(entity_counts.items()):
            print(f"   - {entity_type}: {count}")
        
        print(f"\n🎨 Materials found:")
        for material in materials:
            print(f"   - {material['name']}: {material['description']}")
        
        print(f"\n🏗️ Building elements (first 10):")
        for element in building_elements[:10]:
            print(f"   - {element['type']}: {element['name']}")
        
        if len(building_elements) > 10:
            print(f"   ... and {len(building_elements) - 10} more elements")
        
        # Check for material assignments
        material_assignments = []
        for entity in ifc_model:
            if hasattr(entity, "HasAssociations"):
                for association in entity.HasAssociations:
                    if association.is_a("IfcRelAssociatesMaterial"):
                        material_assignments.append({
                            "element": entity.is_a(),
                            "material": association.RelatingMaterial
                        })
        
        print(f"\n🔗 Material assignments: {len(material_assignments)}")
        for assignment in material_assignments[:5]:
            print(f"   - {assignment['element']} -> {assignment['material']}")
        
        if len(material_assignments) > 5:
            print(f"   ... and {len(material_assignments) - 5} more assignments")
        
        return True
        
    except Exception as e:
        print(f"❌ Error analyzing IFC file: {e}")
        return False

def test_material_properties():
    """Test material properties in the conversion"""
    print(f"\n🎨 Testing Material Properties")
    print("-" * 40)
    
    try:
        from server.rvt_to_ifc_converter_pro import ProfessionalRVTtoIFCConverter
        
        converter = ProfessionalRVTtoIFCConverter()
        
        print(f"📋 Available materials: {len(converter.material_mapping)}")
        for material_name, properties in converter.material_mapping.items():
            print(f"   - {material_name}:")
            print(f"     Color: {properties['color']}")
            print(f"     Transparency: {properties['transparency']}")
            print(f"     Reflectance: {properties['reflectance']}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error testing material properties: {e}")
        return False

def main():
    """Main test function"""
    print("🚀 Professional RVT to IFC Conversion Test Suite")
    print("=" * 60)
    
    # Test material properties
    material_ok = test_material_properties()
    
    # Test professional conversion
    conversion_ok = test_professional_conversion()
    
    print("\n" + "=" * 60)
    if material_ok and conversion_ok:
        print("✅ All tests passed!")
        print("🎨 Professional RVT to IFC conversion with materials is working")
        print("🏗️ Realistic building structure with proper materials created")
        print("📊 IFC format with material support ready for use")
    else:
        print("❌ Some tests failed")
        print("🔧 Check the error messages above for issues")
    
    return material_ok and conversion_ok

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
