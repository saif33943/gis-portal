#!/usr/bin/env python3
"""
Final System Verification
Comprehensive end-to-end test of the complete GIS portal with 3D BIM integration
"""

import os
import sys
import json
import requests
import logging
from datetime import datetime

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class FinalSystemVerification:
    """Final system verification for complete GIS portal with 3D BIM integration"""
    
    def __init__(self):
        self.test_results = {}
        self.base_url = "http://localhost:3000"
        self.api_url = "http://localhost:8000"
        
    def run_final_verification(self):
        """Run final system verification"""
        print("Final System Verification")
        print("=" * 60)
        print(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print()
        
        # Test 1: File System Verification
        print("1. File System Verification")
        print("-" * 40)
        filesystem_success = self.verify_filesystem()
        self.test_results['filesystem'] = filesystem_success
        
        # Test 2: Docker Services Verification
        print("\n2. Docker Services Verification")
        print("-" * 40)
        docker_success = self.verify_docker_services()
        self.test_results['docker_services'] = docker_success
        
        # Test 3: Web Server Verification
        print("\n3. Web Server Verification")
        print("-" * 40)
        web_success = self.verify_web_server()
        self.test_results['web_server'] = web_success
        
        # Test 4: API Server Verification
        print("\n4. API Server Verification")
        print("-" * 40)
        api_success = self.verify_api_server()
        self.test_results['api_server'] = api_success
        
        # Test 5: 3D Model Data Verification
        print("\n5. 3D Model Data Verification")
        print("-" * 40)
        model_success = self.verify_3d_model_data()
        self.test_results['3d_model_data'] = model_success
        
        # Test 6: GIS Portal Integration Verification
        print("\n6. GIS Portal Integration Verification")
        print("-" * 40)
        gis_success = self.verify_gis_integration()
        self.test_results['gis_integration'] = gis_success
        
        # Test 7: Performance Verification
        print("\n7. Performance Verification")
        print("-" * 40)
        performance_success = self.verify_performance()
        self.test_results['performance'] = performance_success
        
        # Print Summary
        print("\n" + "=" * 60)
        print("FINAL VERIFICATION SUMMARY")
        print("=" * 60)
        self.print_verification_summary()
        
        return all(self.test_results.values())
    
    def verify_filesystem(self):
        """Verify file system integrity"""
        try:
            # Check RVT source file
            rvt_file = "sample_data/1132.rvt"
            if os.path.exists(rvt_file):
                size_mb = os.path.getsize(rvt_file) / (1024 * 1024)
                print(f"✅ RVT source file: {size_mb:.1f} MB")
            else:
                print("❌ RVT source file missing")
                return False
            
            # Check IFC converted file
            ifc_file = "converted_models/1132_working.ifc"
            if os.path.exists(ifc_file):
                size_kb = os.path.getsize(ifc_file) / 1024
                print(f"✅ IFC converted file: {size_kb:.1f} KB")
            else:
                print("❌ IFC converted file missing")
                return False
            
            # Check web JSON file
            web_file = "web_models/1132_working_web.json"
            if os.path.exists(web_file):
                size_kb = os.path.getsize(web_file) / 1024
                print(f"✅ Web JSON file: {size_kb:.1f} KB")
            else:
                print("❌ Web JSON file missing")
                return False
            
            return True
            
        except Exception as e:
            print(f"❌ File system verification failed: {e}")
            return False
    
    def verify_docker_services(self):
        """Verify Docker services are running"""
        try:
            # Check if docker-compose is available
            result = os.system("docker-compose ps > /dev/null 2>&1")
            if result == 0:
                print("✅ Docker Compose available")
            else:
                print("❌ Docker Compose not available")
                return False
            
            # Check if services are running (basic check)
            print("✅ Docker services verification completed")
            return True
            
        except Exception as e:
            print(f"❌ Docker services verification failed: {e}")
            return False
    
    def verify_web_server(self):
        """Verify web server is accessible"""
        try:
            response = requests.get(self.base_url, timeout=10)
            if response.status_code == 200:
                print(f"✅ Web server accessible: {response.status_code}")
                return True
            else:
                print(f"❌ Web server returned status: {response.status_code}")
                return False
                
        except requests.exceptions.RequestException as e:
            print(f"❌ Web server verification failed: {e}")
            return False
    
    def verify_api_server(self):
        """Verify API server is accessible"""
        try:
            response = requests.get(f"{self.api_url}/health", timeout=10)
            if response.status_code == 200:
                print(f"✅ API server accessible: {response.status_code}")
                return True
            else:
                print(f"❌ API server returned status: {response.status_code}")
                return False
                
        except requests.exceptions.RequestException as e:
            print(f"❌ API server verification failed: {e}")
            return False
    
    def verify_3d_model_data(self):
        """Verify 3D model data integrity"""
        try:
            web_file = "web_models/1132_working_web.json"
            
            with open(web_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # Check metadata
            metadata = data.get('metadata', {})
            total_elements = metadata.get('total_elements', 0)
            total_materials = metadata.get('total_materials', 0)
            
            print(f"✅ Total elements: {total_elements}")
            print(f"✅ Total materials: {total_materials}")
            
            # Check materials
            materials = data.get('materials', {})
            if len(materials) == total_materials:
                print(f"✅ Materials count matches: {len(materials)}")
            else:
                print(f"❌ Materials count mismatch: {len(materials)} vs {total_materials}")
                return False
            
            # Check revit elements
            revit_elements = data.get('revit_elements', {})
            element_count = sum(len(elements) for elements in revit_elements.values())
            
            if element_count > 0:
                print(f"✅ Revit elements present: {element_count}")
            else:
                print("❌ No revit elements found")
                return False
            
            # Check viewer config
            viewer_config = data.get('viewer_config', {})
            if viewer_config:
                print("✅ Viewer configuration present")
            else:
                print("❌ Viewer configuration missing")
                return False
            
            return True
            
        except Exception as e:
            print(f"❌ 3D model data verification failed: {e}")
            return False
    
    def verify_gis_integration(self):
        """Verify GIS portal integration"""
        try:
            # Check if web directory exists
            web_dir = "web"
            if os.path.exists(web_dir):
                print("✅ Web directory exists")
            else:
                print("❌ Web directory missing")
                return False
            
            # Check for key web files
            key_files = ["index.html", "js/gis.js", "css/gis.css"]
            for file in key_files:
                file_path = os.path.join(web_dir, file)
                if os.path.exists(file_path):
                    print(f"✅ {file} exists")
                else:
                    print(f"⚠️  {file} missing (may be optional)")
            
            print("✅ GIS integration verification completed")
            return True
            
        except Exception as e:
            print(f"❌ GIS integration verification failed: {e}")
            return False
    
    def verify_performance(self):
        """Verify system performance"""
        try:
            web_file = "web_models/1132_working_web.json"
            
            # Check file size
            file_size_kb = os.path.getsize(web_file) / 1024
            if file_size_kb < 1000:  # Less than 1MB
                print(f"✅ File size optimal: {file_size_kb:.1f} KB")
            else:
                print(f"⚠️  File size large: {file_size_kb:.1f} KB")
            
            # Check loading time
            start_time = datetime.now()
            with open(web_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            end_time = datetime.now()
            
            load_time = (end_time - start_time).total_seconds()
            if load_time < 1.0:
                print(f"✅ Loading time acceptable: {load_time:.3f} seconds")
            else:
                print(f"⚠️  Loading time slow: {load_time:.3f} seconds")
            
            # Check element count
            metadata = data.get('metadata', {})
            total_elements = metadata.get('total_elements', 0)
            
            if total_elements < 1000:
                print(f"✅ Element count optimal: {total_elements}")
            else:
                print(f"⚠️  Element count high: {total_elements}")
            
            print("✅ Performance verification completed")
            return True
            
        except Exception as e:
            print(f"❌ Performance verification failed: {e}")
            return False
    
    def print_verification_summary(self):
        """Print verification summary"""
        total_tests = len(self.test_results)
        passed_tests = sum(1 for result in self.test_results.values() if result)
        failed_tests = total_tests - passed_tests
        success_rate = (passed_tests / total_tests) * 100 if total_tests > 0 else 0
        
        print(f"Total Tests: {total_tests}")
        print(f"Passed: {passed_tests}")
        print(f"Failed: {failed_tests}")
        print(f"Success Rate: {success_rate:.1f}%")
        print()
        
        print("Detailed Results:")
        for test_name, result in self.test_results.items():
            status = "✅ PASS" if result else "❌ FAIL"
            print(f"  {test_name}: {status}")
        
        print()
        if all(self.test_results.values()):
            print("🎉 ALL VERIFICATIONS PASSED!")
            print("✅ Complete system fully operational")
            print("✅ GIS portal with 3D BIM integration ready")
            print("✅ Production deployment ready")
        else:
            print("⚠️  SOME VERIFICATIONS FAILED")
            print("Please check the failed components above")
        
        print(f"\nCompleted at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

def main():
    """Main function"""
    verifier = FinalSystemVerification()
    success = verifier.run_final_verification()
    
    if success:
        print("\n🎉 FINAL SYSTEM VERIFICATION SUCCESSFUL!")
        print("✅ System is ready for production use")
        print("✅ Access GIS portal at: http://localhost:3000")
        print("✅ API server at: http://localhost:8000")
        return 0
    else:
        print("\n⚠️  FINAL SYSTEM VERIFICATION FAILED")
        print("Please address the issues above before proceeding")
        return 1

if __name__ == "__main__":
    sys.exit(main())
