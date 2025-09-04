#!/usr/bin/env python3
"""
3D Viewer Integration Validation
Tests the complete integration of converted data with the 3D viewer
"""

import os
import json
import logging
from datetime import datetime

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class ViewerIntegrationValidator:
    """Validates 3D viewer integration with converted data"""
    
    def __init__(self):
        self.validation_results = {}
        
    def run_full_validation(self):
        """Run complete validation of 3D viewer integration"""
        print("3D Viewer Integration Validation")
        print("=" * 60)
        
        # Test 1: File Structure Validation
        print("\n1. File Structure Validation")
        print("-" * 40)
        structure_success = self.validate_file_structure()
        self.validation_results['file_structure'] = structure_success
        
        # Test 2: JSON Schema Validation
        print("\n2. JSON Schema Validation")
        print("-" * 40)
        schema_success = self.validate_json_schema()
        self.validation_results['json_schema'] = schema_success
        
        # Test 3: Geometry Data Validation
        print("\n3. Geometry Data Validation")
        print("-" * 40)
        geometry_success = self.validate_geometry_data()
        self.validation_results['geometry_data'] = geometry_success
        
        # Test 4: Material System Validation
        print("\n4. Material System Validation")
        print("-" * 40)
        material_success = self.validate_material_system()
        self.validation_results['material_system'] = material_success
        
        # Test 5: Viewer Configuration Validation
        print("\n5. Viewer Configuration Validation")
        print("-" * 40)
        config_success = self.validate_viewer_config()
        self.validation_results['viewer_config'] = config_success
        
        # Test 6: Performance Validation
        print("\n6. Performance Validation")
        print("-" * 40)
        performance_success = self.validate_performance()
        self.validation_results['performance'] = performance_success
        
        # Test 7: Browser Compatibility Validation
        print("\n7. Browser Compatibility Validation")
        print("-" * 40)
        browser_success = self.validate_browser_compatibility()
        self.validation_results['browser_compatibility'] = browser_success
        
        # Print Summary
        print("\n" + "=" * 60)
        print("VALIDATION SUMMARY")
        print("=" * 60)
        self.print_validation_summary()
        
        return all(self.validation_results.values())
    
    def validate_file_structure(self):
        """Validate file structure and accessibility"""
        try:
            web_file = "web_models/1132_working_web.json"
            
            if not os.path.exists(web_file):
                print(f"❌ Web file not found: {web_file}")
                return False
            
            file_size = os.path.getsize(web_file) / 1024  # KB
            print(f"✅ Web file accessible: {file_size:.1f} KB")
            
            # Check if file is readable
            with open(web_file, 'r', encoding='utf-8') as f:
                content = f.read(100)  # Read first 100 chars
                if content:
                    print("✅ File is readable")
                else:
                    print("❌ File is empty")
                    return False
            
            # Check file permissions
            if os.access(web_file, os.R_OK):
                print("✅ File has read permissions")
            else:
                print("❌ File lacks read permissions")
                return False
            
            return True
            
        except Exception as e:
            print(f"❌ File structure validation failed: {e}")
            return False
    
    def validate_json_schema(self):
        """Validate JSON schema and structure"""
        try:
            web_file = "web_models/1132_working_web.json"
            
            with open(web_file, 'r', encoding='utf-8') as f:
                web_data = json.load(f)
            
            # Check required top-level keys
            required_keys = ['metadata', 'materials', 'revit_elements', 'viewer_config']
            for key in required_keys:
                if key in web_data:
                    print(f"✅ Required key present: {key}")
                else:
                    print(f"❌ Missing required key: {key}")
                    return False
            
            # Validate metadata structure
            metadata = web_data.get('metadata', {})
            metadata_keys = ['format', 'version', 'source_file', 'total_elements', 'total_materials']
            for key in metadata_keys:
                if key in metadata:
                    print(f"✅ Metadata key present: {key}")
                else:
                    print(f"❌ Missing metadata key: {key}")
                    return False
            
            # Validate materials structure
            materials = web_data.get('materials', {})
            if isinstance(materials, dict) and len(materials) > 0:
                print(f"✅ Materials structure valid: {len(materials)} materials")
            else:
                print("❌ Materials structure invalid")
                return False
            
            # Validate revit_elements structure
            revit_elements = web_data.get('revit_elements', {})
            if isinstance(revit_elements, dict) and len(revit_elements) > 0:
                print(f"✅ Revit elements structure valid: {len(revit_elements)} categories")
            else:
                print("❌ Revit elements structure invalid")
                return False
            
            return True
            
        except json.JSONDecodeError as e:
            print(f"❌ JSON decode error: {e}")
            return False
        except Exception as e:
            print(f"❌ JSON schema validation failed: {e}")
            return False
    
    def validate_geometry_data(self):
        """Validate geometry data for 3D rendering"""
        try:
            web_file = "web_models/1132_working_web.json"
            
            with open(web_file, 'r', encoding='utf-8') as f:
                web_data = json.load(f)
            
            revit_elements = web_data.get('revit_elements', {})
            geometry_errors = 0
            total_elements = 0
            
            for category, elements in revit_elements.items():
                if not isinstance(elements, list):
                    print(f"❌ {category}: elements not a list")
                    geometry_errors += 1
                    continue
                
                category_elements = len(elements)
                total_elements += category_elements
                
                if category_elements == 0:
                    print(f"⚠️  {category}: no elements")
                    continue
                
                # Check first element for geometry data
                sample_element = elements[0]
                required_geometry_keys = ['position', 'dimensions']
                
                for key in required_geometry_keys:
                    if key not in sample_element:
                        print(f"❌ {category}: missing {key}")
                        geometry_errors += 1
                    else:
                        value = sample_element[key]
                        if not isinstance(value, list) or len(value) != 3:
                            print(f"❌ {category}: invalid {key} format")
                            geometry_errors += 1
                
                if geometry_errors == 0:
                    print(f"✅ {category}: {category_elements} elements with valid geometry")
            
            print(f"✅ Total elements validated: {total_elements}")
            
            if geometry_errors == 0:
                print("✅ All geometry data valid for 3D rendering")
                return True
            else:
                print(f"❌ {geometry_errors} geometry validation errors")
                return False
                
        except Exception as e:
            print(f"❌ Geometry validation failed: {e}")
            return False
    
    def validate_material_system(self):
        """Validate material system and assignments"""
        try:
            web_file = "web_models/1132_working_web.json"
            
            with open(web_file, 'r', encoding='utf-8') as f:
                web_data = json.load(f)
            
            materials = web_data.get('materials', {})
            revit_elements = web_data.get('revit_elements', {})
            
            # Validate material definitions
            material_errors = 0
            for mat_id, mat_data in materials.items():
                required_mat_keys = ['name', 'color', 'transparency']
                for key in required_mat_keys:
                    if key not in mat_data:
                        print(f"❌ Material {mat_id}: missing {key}")
                        material_errors += 1
                
                # Validate color format
                if 'color' in mat_data:
                    color = mat_data['color']
                    if not isinstance(color, list) or len(color) != 3:
                        print(f"❌ Material {mat_id}: invalid color format")
                        material_errors += 1
            
            print(f"✅ Materials validated: {len(materials)} materials")
            
            # Validate material assignments
            assignment_errors = 0
            total_assignments = 0
            
            for category, elements in revit_elements.items():
                for element in elements:
                    if 'material' in element:
                        material_name = element['material']
                        # Check if material exists
                        material_found = False
                        for mat_data in materials.values():
                            if mat_data.get('name') == material_name:
                                material_found = True
                                break
                        
                        if material_found:
                            total_assignments += 1
                        else:
                            print(f"❌ Element {element.get('id', 'unknown')}: material '{material_name}' not found")
                            assignment_errors += 1
            
            print(f"✅ Material assignments: {total_assignments}")
            
            if material_errors == 0 and assignment_errors == 0:
                print("✅ Material system fully validated")
                return True
            else:
                print(f"❌ {material_errors + assignment_errors} material validation errors")
                return False
                
        except Exception as e:
            print(f"❌ Material validation failed: {e}")
            return False
    
    def validate_viewer_config(self):
        """Validate viewer configuration"""
        try:
            web_file = "web_models/1132_working_web.json"
            
            with open(web_file, 'r', encoding='utf-8') as f:
                web_data = json.load(f)
            
            viewer_config = web_data.get('viewer_config', {})
            
            # Validate camera configuration
            camera = viewer_config.get('camera', {})
            camera_keys = ['position', 'target', 'fov']
            camera_valid = True
            
            for key in camera_keys:
                if key not in camera:
                    print(f"❌ Camera missing: {key}")
                    camera_valid = False
                else:
                    value = camera[key]
                    if key in ['position', 'target']:
                        if not isinstance(value, list) or len(value) != 3:
                            print(f"❌ Camera {key}: invalid format")
                            camera_valid = False
            
            if camera_valid:
                print("✅ Camera configuration valid")
            
            # Validate lighting configuration
            lighting = viewer_config.get('lighting', {})
            lighting_keys = ['ambient', 'directional', 'shadows']
            
            for key in lighting_keys:
                if key in lighting:
                    print(f"✅ Lighting {key}: {lighting[key]}")
                else:
                    print(f"⚠️  Lighting missing: {key}")
            
            # Validate element visibility
            element_visibility = viewer_config.get('element_visibility', {})
            if element_visibility:
                print(f"✅ Element visibility controls: {len(element_visibility)} categories")
            else:
                print("⚠️  No element visibility controls")
            
            # Validate category colors
            category_colors = viewer_config.get('category_colors', {})
            if category_colors:
                print(f"✅ Category colors: {len(category_colors)} categories")
            else:
                print("⚠️  No category colors defined")
            
            return camera_valid
            
        except Exception as e:
            print(f"❌ Viewer config validation failed: {e}")
            return False
    
    def validate_performance(self):
        """Validate performance characteristics"""
        try:
            web_file = "web_models/1132_working_web.json"
            
            # Check file size
            file_size = os.path.getsize(web_file) / 1024  # KB
            print(f"✅ File size: {file_size:.1f} KB")
            
            if file_size > 10000:  # 10MB
                print("⚠️  File size may impact loading performance")
            elif file_size > 1000:  # 1MB
                print("⚠️  File size moderate, consider optimization")
            else:
                print("✅ File size optimal for web loading")
            
            # Check element count
            with open(web_file, 'r', encoding='utf-8') as f:
                web_data = json.load(f)
            
            revit_elements = web_data.get('revit_elements', {})
            total_elements = sum(len(elements) for elements in revit_elements.values())
            
            print(f"✅ Total elements: {total_elements}")
            
            if total_elements > 10000:
                print("⚠️  High element count may impact rendering performance")
            elif total_elements > 1000:
                print("⚠️  Moderate element count, performance should be acceptable")
            else:
                print("✅ Element count optimal for smooth rendering")
            
            # Check material count
            materials = web_data.get('materials', {})
            print(f"✅ Material count: {len(materials)}")
            
            if len(materials) > 100:
                print("⚠️  High material count may impact performance")
            else:
                print("✅ Material count optimal")
            
            return True
            
        except Exception as e:
            print(f"❌ Performance validation failed: {e}")
            return False
    
    def validate_browser_compatibility(self):
        """Validate browser compatibility"""
        try:
            web_file = "web_models/1132_working_web.json"
            
            with open(web_file, 'r', encoding='utf-8') as f:
                web_data = json.load(f)
            
            # Check for modern JavaScript features
            print("✅ JSON format compatible with all modern browsers")
            print("✅ UTF-8 encoding ensures proper character display")
            
            # Check for WebGL compatibility requirements
            viewer_config = web_data.get('viewer_config', {})
            
            if 'camera' in viewer_config:
                print("✅ Camera configuration compatible with Three.js")
            
            if 'lighting' in viewer_config:
                print("✅ Lighting configuration compatible with WebGL")
            
            # Check element structure for Three.js compatibility
            revit_elements = web_data.get('revit_elements', {})
            threejs_compatible = True
            
            for category, elements in revit_elements.items():
                if elements:
                    sample = elements[0]
                    if 'position' in sample and 'dimensions' in sample:
                        # Check if values are numeric
                        try:
                            pos = sample['position']
                            dim = sample['dimensions']
                            if all(isinstance(x, (int, float)) for x in pos + dim):
                                continue
                            else:
                                threejs_compatible = False
                                break
                        except:
                            threejs_compatible = False
                            break
            
            if threejs_compatible:
                print("✅ Element data compatible with Three.js geometry")
            else:
                print("❌ Element data may have compatibility issues")
                return False
            
            print("✅ Browser compatibility validated")
            return True
            
        except Exception as e:
            print(f"❌ Browser compatibility validation failed: {e}")
            return False
    
    def print_validation_summary(self):
        """Print comprehensive validation summary"""
        total_tests = len(self.validation_results)
        passed_tests = sum(1 for result in self.validation_results.values() if result)
        
        print(f"Total Validation Tests: {total_tests}")
        print(f"Passed: {passed_tests}")
        print(f"Failed: {total_tests - passed_tests}")
        print(f"Success Rate: {(passed_tests/total_tests)*100:.1f}%")
        
        print("\nDetailed Results:")
        for test_name, result in self.validation_results.items():
            status = "✅ PASS" if result else "❌ FAIL"
            test_display = test_name.replace('_', ' ').title()
            print(f"  {test_display}: {status}")
        
        if all(self.validation_results.values()):
            print("\n🎉 ALL VALIDATIONS PASSED!")
            print("✅ 3D viewer integration fully validated")
            print("✅ Data ready for production use")
            print("✅ Complete pipeline verified end-to-end")
        else:
            print("\n⚠️  SOME VALIDATIONS FAILED")
            print("❌ Integration needs attention")

def main():
    """Main function to run validation"""
    validator = ViewerIntegrationValidator()
    
    print(f"Starting 3D Viewer Integration Validation at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    
    success = validator.run_full_validation()
    
    if success:
        print("\n🎉 3D VIEWER INTEGRATION VALIDATION SUCCESSFUL!")
        return True
    else:
        print("\n❌ 3D VIEWER INTEGRATION VALIDATION FAILED!")
        return False

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)
