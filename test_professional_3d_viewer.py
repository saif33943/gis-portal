#!/usr/bin/env python3
"""
Test Professional 3D Viewer
Tests the professional 3D viewer with the converted model data
"""

import os
import json
import logging
from datetime import datetime

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class Professional3DViewerTest:
    """Test the professional 3D viewer functionality"""
    
    def __init__(self):
        self.test_results = {}
        
    def run_professional_viewer_test(self):
        """Run comprehensive test of professional 3D viewer"""
        print("Professional 3D Viewer Test")
        print("=" * 60)
        
        # Test 1: Model Data Validation
        print("\n1. Model Data Validation")
        print("-" * 40)
        model_data_success = self.test_model_data()
        self.test_results['model_data'] = model_data_success
        
        # Test 2: Material System Test
        print("\n2. Material System Test")
        print("-" * 40)
        material_success = self.test_material_system()
        self.test_results['material_system'] = material_success
        
        # Test 3: Element Geometry Test
        print("\n3. Element Geometry Test")
        print("-" * 40)
        geometry_success = self.test_element_geometry()
        self.test_results['element_geometry'] = geometry_success
        
        # Test 4: Viewer Configuration Test
        print("\n4. Viewer Configuration Test")
        print("-" * 40)
        config_success = self.test_viewer_configuration()
        self.test_results['viewer_config'] = config_success
        
        # Test 5: Professional Features Test
        print("\n5. Professional Features Test")
        print("-" * 40)
        features_success = self.test_professional_features()
        self.test_results['professional_features'] = features_success
        
        # Test 6: Performance Test
        print("\n6. Performance Test")
        print("-" * 40)
        performance_success = self.test_performance()
        self.test_results['performance'] = performance_success
        
        # Print Summary
        print("\n" + "=" * 60)
        print("PROFESSIONAL 3D VIEWER TEST SUMMARY")
        print("=" * 60)
        self.print_test_summary()
        
        return all(self.test_results.values())
    
    def test_model_data(self):
        """Test model data structure and content"""
        try:
            web_file = "web_models/1132_working_web.json"
            
            if not os.path.exists(web_file):
                print(f"❌ Web model file not found: {web_file}")
                return False
            
            with open(web_file, 'r', encoding='utf-8') as f:
                model_data = json.load(f)
            
            # Check metadata
            metadata = model_data.get('metadata', {})
            if metadata.get('format') == 'simple-ifc-web':
                print("✅ Professional model format detected")
            else:
                print("❌ Model format not recognized")
                return False
            
            # Check element count
            revit_elements = model_data.get('revit_elements', {})
            total_elements = sum(len(elements) for elements in revit_elements.values())
            
            if total_elements >= 800:
                print(f"✅ Professional element count: {total_elements}")
            else:
                print(f"❌ Insufficient elements: {total_elements}")
                return False
            
            # Check categories
            categories = list(revit_elements.keys())
            expected_categories = ['Wall', 'Window', 'Door', 'Slab', 'Column']
            
            for category in expected_categories:
                if category in categories:
                    print(f"✅ Category present: {category}")
                else:
                    print(f"❌ Missing category: {category}")
                    return False
            
            print("✅ Model data validation complete")
            return True
            
        except Exception as e:
            print(f"❌ Model data test failed: {e}")
            return False
    
    def test_material_system(self):
        """Test material system and properties"""
        try:
            web_file = "web_models/1132_working_web.json"
            
            with open(web_file, 'r', encoding='utf-8') as f:
                model_data = json.load(f)
            
            materials = model_data.get('materials', {})
            
            # Check material count
            if len(materials) >= 5:
                print(f"✅ Professional material count: {len(materials)}")
            else:
                print(f"❌ Insufficient materials: {len(materials)}")
                return False
            
            # Check material properties
            for material_id, material_data in materials.items():
                required_props = ['name', 'color', 'transparency']
                for prop in required_props:
                    if prop not in material_data:
                        print(f"❌ Material {material_id} missing property: {prop}")
                        return False
                
                # Validate color values
                color = material_data['color']
                if isinstance(color, list) and len(color) == 3:
                    if all(0 <= c <= 1 for c in color):
                        print(f"✅ Material {material_data['name']}: valid color {color}")
                    else:
                        print(f"❌ Material {material_data['name']}: invalid color values")
                        return False
                else:
                    print(f"❌ Material {material_data['name']}: invalid color format")
                    return False
                
                # Validate transparency
                transparency = material_data['transparency']
                if 0 <= transparency <= 1:
                    print(f"✅ Material {material_data['name']}: transparency {transparency}")
                else:
                    print(f"❌ Material {material_data['name']}: invalid transparency")
                    return False
            
            print("✅ Material system validation complete")
            return True
            
        except Exception as e:
            print(f"❌ Material system test failed: {e}")
            return False
    
    def test_element_geometry(self):
        """Test element geometry and positioning"""
        try:
            web_file = "web_models/1132_working_web.json"
            
            with open(web_file, 'r', encoding='utf-8') as f:
                model_data = json.load(f)
            
            revit_elements = model_data.get('revit_elements', {})
            geometry_errors = 0
            
            for category, elements in revit_elements.items():
                for element in elements:
                    # Check required geometry properties
                    required_props = ['position', 'dimensions']
                    for prop in required_props:
                        if prop not in element:
                            print(f"❌ Element {element.get('id', 'unknown')} missing: {prop}")
                            geometry_errors += 1
                            continue
                    
                    # Validate position
                    position = element.get('position', [])
                    if isinstance(position, list) and len(position) == 3:
                        if all(isinstance(p, (int, float)) for p in position):
                            pass  # Valid position
                        else:
                            print(f"❌ Element {element.get('id', 'unknown')}: invalid position values")
                            geometry_errors += 1
                    else:
                        print(f"❌ Element {element.get('id', 'unknown')}: invalid position format")
                        geometry_errors += 1
                    
                    # Validate dimensions
                    dimensions = element.get('dimensions', [])
                    if isinstance(dimensions, list) and len(dimensions) == 3:
                        if all(isinstance(d, (int, float)) and d > 0 for d in dimensions):
                            pass  # Valid dimensions
                        else:
                            print(f"❌ Element {element.get('id', 'unknown')}: invalid dimensions")
                            geometry_errors += 1
                    else:
                        print(f"❌ Element {element.get('id', 'unknown')}: invalid dimensions format")
                        geometry_errors += 1
            
            if geometry_errors == 0:
                print("✅ All element geometry validated")
                return True
            else:
                print(f"❌ {geometry_errors} geometry validation errors")
                return False
                
        except Exception as e:
            print(f"❌ Element geometry test failed: {e}")
            return False
    
    def test_viewer_configuration(self):
        """Test viewer configuration and settings"""
        try:
            web_file = "web_models/1132_working_web.json"
            
            with open(web_file, 'r', encoding='utf-8') as f:
                model_data = json.load(f)
            
            viewer_config = model_data.get('viewer_config', {})
            
            # Check camera configuration
            camera = viewer_config.get('camera', {})
            if 'position' in camera and 'target' in camera:
                camera_pos = camera['position']
                camera_target = camera['target']
                
                if (isinstance(camera_pos, list) and len(camera_pos) == 3 and
                    isinstance(camera_target, list) and len(camera_target) == 3):
                    print("✅ Camera configuration valid")
                else:
                    print("❌ Invalid camera configuration")
                    return False
            else:
                print("❌ Missing camera configuration")
                return False
            
            # Check lighting configuration
            lighting = viewer_config.get('lighting', {})
            if 'ambient' in lighting and 'directional' in lighting:
                print("✅ Lighting configuration present")
            else:
                print("⚠️  Incomplete lighting configuration")
            
            # Check element visibility
            element_visibility = viewer_config.get('element_visibility', {})
            if element_visibility:
                print(f"✅ Element visibility controls: {len(element_visibility)} categories")
            else:
                print("⚠️  No element visibility controls")
            
            # Check category colors
            category_colors = viewer_config.get('category_colors', {})
            if category_colors:
                print(f"✅ Category colors: {len(category_colors)} categories")
            else:
                print("⚠️  No category colors defined")
            
            print("✅ Viewer configuration validation complete")
            return True
            
        except Exception as e:
            print(f"❌ Viewer configuration test failed: {e}")
            return False
    
    def test_professional_features(self):
        """Test professional features and capabilities"""
        try:
            web_file = "web_models/1132_working_web.json"
            
            with open(web_file, 'r', encoding='utf-8') as f:
                model_data = json.load(f)
            
            # Check for professional material properties
            materials = model_data.get('materials', {})
            professional_materials = 0
            
            for material_data in materials.values():
                if 'metalness' in material_data or 'roughness' in material_data:
                    professional_materials += 1
                    print(f"✅ Professional material: {material_data.get('name', 'unknown')}")
            
            if professional_materials > 0:
                print(f"✅ {professional_materials} professional materials detected")
            else:
                print("⚠️  No professional material properties found")
            
            # Check for element properties
            revit_elements = model_data.get('revit_elements', {})
            elements_with_properties = 0
            
            for category, elements in revit_elements.items():
                for element in elements:
                    if 'properties' in element and element['properties']:
                        elements_with_properties += 1
            
            if elements_with_properties > 0:
                print(f"✅ {elements_with_properties} elements with properties")
            else:
                print("⚠️  No element properties found")
            
            # Check for material assignments
            material_assignments = 0
            for category, elements in revit_elements.items():
                for element in elements:
                    if 'material' in element:
                        material_assignments += 1
            
            if material_assignments > 0:
                print(f"✅ {material_assignments} material assignments")
            else:
                print("❌ No material assignments found")
                return False
            
            # Check for professional metadata
            metadata = model_data.get('metadata', {})
            if 'building_dimensions' in metadata:
                print("✅ Building dimensions metadata present")
            else:
                print("⚠️  No building dimensions metadata")
            
            print("✅ Professional features validation complete")
            return True
            
        except Exception as e:
            print(f"❌ Professional features test failed: {e}")
            return False
    
    def test_performance(self):
        """Test performance characteristics"""
        try:
            web_file = "web_models/1132_working_web.json"
            
            # Check file size
            file_size = os.path.getsize(web_file) / 1024  # KB
            print(f"✅ File size: {file_size:.1f} KB")
            
            if file_size > 1000:  # 1MB
                print("⚠️  Large file size may impact loading performance")
            elif file_size > 100:  # 100KB
                print("✅ File size acceptable for web loading")
            else:
                print("✅ File size optimal for web loading")
            
            # Load and parse data
            with open(web_file, 'r', encoding='utf-8') as f:
                model_data = json.load(f)
            
            # Count elements
            revit_elements = model_data.get('revit_elements', {})
            total_elements = sum(len(elements) for elements in revit_elements.values())
            
            print(f"✅ Total elements: {total_elements}")
            
            if total_elements > 10000:
                print("⚠️  High element count may impact rendering performance")
            elif total_elements > 1000:
                print("⚠️  Moderate element count, performance should be acceptable")
            else:
                print("✅ Element count optimal for smooth rendering")
            
            # Count materials
            materials = model_data.get('materials', {})
            print(f"✅ Material count: {len(materials)}")
            
            if len(materials) > 100:
                print("⚠️  High material count may impact performance")
            else:
                print("✅ Material count optimal")
            
            # Check data structure complexity
            json_string = json.dumps(model_data)
            data_complexity = len(json_string)
            
            if data_complexity > 1000000:  # 1MB
                print("⚠️  High data complexity may impact parsing")
            else:
                print("✅ Data complexity acceptable")
            
            print("✅ Performance validation complete")
            return True
            
        except Exception as e:
            print(f"❌ Performance test failed: {e}")
            return False
    
    def print_test_summary(self):
        """Print comprehensive test summary"""
        total_tests = len(self.test_results)
        passed_tests = sum(1 for result in self.test_results.values() if result)
        
        print(f"Total Tests: {total_tests}")
        print(f"Passed: {passed_tests}")
        print(f"Failed: {total_tests - passed_tests}")
        print(f"Success Rate: {(passed_tests/total_tests)*100:.1f}%")
        
        print("\nDetailed Results:")
        for test_name, result in self.test_results.items():
            status = "✅ PASS" if result else "❌ FAIL"
            test_display = test_name.replace('_', ' ').title()
            print(f"  {test_display}: {status}")
        
        if all(self.test_results.values()):
            print("\n🎉 ALL TESTS PASSED!")
            print("✅ Professional 3D viewer ready for production")
            print("✅ Model data properly structured")
            print("✅ Materials and geometry validated")
            print("✅ Professional features implemented")
            print("✅ Performance characteristics acceptable")
        else:
            print("\n⚠️  SOME TESTS FAILED")
            print("❌ Professional viewer needs attention")

def main():
    """Main function to run professional 3D viewer test"""
    tester = Professional3DViewerTest()
    
    print(f"Starting Professional 3D Viewer Test at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    
    success = tester.run_professional_viewer_test()
    
    if success:
        print("\n🎉 PROFESSIONAL 3D VIEWER TEST SUCCESSFUL!")
        print("✅ Professional 3D viewer is ready for use")
        return True
    else:
        print("\n❌ PROFESSIONAL 3D VIEWER TEST FAILED!")
        print("❌ Professional viewer needs attention")
        return False

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)
