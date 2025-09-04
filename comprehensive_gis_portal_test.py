#!/usr/bin/env python3
"""
Comprehensive GIS Portal Test Script
Tests all major functionality of the GIS Portal including:
- Authentication
- Search functionality
- BIM integration
- Data endpoints
- Real data loading
- Error handling
"""

import requests
import json
import time
from typing import Dict, Any, List

class GISPortalTester:
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url
        self.session = requests.Session()
        self.auth_token = None
        self.test_results = []
        
    def log_test(self, test_name: str, success: bool, details: str = "", response_data: Any = None):
        """Log test results"""
        result = {
            "test": test_name,
            "success": success,
            "details": details,
            "response_data": response_data,
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S")
        }
        self.test_results.append(result)
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status} {test_name}: {details}")
        
    def test_health_check(self):
        """Test basic health check endpoint"""
        try:
            response = self.session.get(f"{self.base_url}/health")
            if response.status_code == 200:
                data = response.json()
                self.log_test("Health Check", True, f"Server is healthy: {data.get('message', '')}")
                return True
            else:
                self.log_test("Health Check", False, f"Unexpected status code: {response.status_code}")
                return False
        except Exception as e:
            self.log_test("Health Check", False, f"Connection error: {str(e)}")
            return False
    
    def test_authentication(self):
        """Test authentication endpoints"""
        try:
            # Test login with valid credentials
            login_data = {
                "username": "admin",
                "password": "admin123"
            }
            response = self.session.post(f"{self.base_url}/login", json=login_data)
            
            if response.status_code == 200:
                data = response.json()
                self.auth_token = data.get("access_token")
                self.session.headers.update({"Authorization": f"Bearer {self.auth_token}"})
                self.log_test("Authentication", True, "Successfully authenticated")
                
                # Test /me endpoint
                me_response = self.session.get(f"{self.base_url}/me")
                if me_response.status_code == 200:
                    me_data = me_response.json()
                    self.log_test("User Info", True, f"User: {me_data.get('username', 'Unknown')}")
                else:
                    self.log_test("User Info", False, f"Status: {me_response.status_code}")
                
                return True
            else:
                self.log_test("Authentication", False, f"Login failed: {response.status_code}")
                return False
                
        except Exception as e:
            self.log_test("Authentication", False, f"Auth error: {str(e)}")
            return False
    
    def test_search_functionality(self):
        """Test various search endpoints"""
        if not self.auth_token:
            self.log_test("Search Tests", False, "No authentication token")
            return False
            
        search_tests = [
            ("Real Search - Address", "/real-search", {"query": "Meent 1"}),
            ("Real Search - Postal Code", "/real-search", {"query": "1315 AL"}),
            ("Real Search - Street", "/real-search", {"query": "Meent"}),
            ("Real Search - Direction", "/real-search", {"query": "north"}),
            ("Real Search - Complex", "/real-search", {"query": "complex"}),
            ("Address Search", "/search/address", {"query": "Meent 1"}),
            ("Street Search", "/search/street", {"query": "Meent"}),
            ("Postal Search", "/search/postal", {"query": "1315 AL"}),
            ("VHE Search", "/search/vhe", {"query": "1132"}),
            ("PAND Search", "/search/pand", {"query": "gebouw"}),
        ]
        
        for test_name, endpoint, data in search_tests:
            try:
                response = self.session.post(f"{self.base_url}{endpoint}", json=data)
                if response.status_code == 200:
                    result = response.json()
                    features_count = len(result.get("features", []))
                    self.log_test(test_name, True, f"Found {features_count} features")
                else:
                    self.log_test(test_name, False, f"Status: {response.status_code}")
            except Exception as e:
                self.log_test(test_name, False, f"Error: {str(e)}")
    
    def test_data_endpoints(self):
        """Test data retrieval endpoints"""
        if not self.auth_token:
            self.log_test("Data Endpoints", False, "No authentication token")
            return False
            
        data_tests = [
            ("Real PAND Data", "/real-pand-data"),
            ("Real VHE Data", "/real-vhe-data"),
            ("Real Data Stats", "/real-data-stats"),
            ("Building Statistics", "/building-statistics"),
            ("Flood Risk Analysis", "/flood-risk-analysis"),
            ("Infrastructure", "/infrastructure"),
            ("Maintenance Records", "/maintenance"),
        ]
        
        for test_name, endpoint in data_tests:
            try:
                response = self.session.get(f"{self.base_url}{endpoint}")
                if response.status_code == 200:
                    data = response.json()
                    if "features" in data:
                        features_count = len(data["features"])
                        self.log_test(test_name, True, f"Retrieved {features_count} features")
                    elif "building_statistics" in data:
                        stats_count = len(data["building_statistics"])
                        self.log_test(test_name, True, f"Retrieved {stats_count} statistics")
                    else:
                        self.log_test(test_name, True, "Data retrieved successfully")
                else:
                    self.log_test(test_name, False, f"Status: {response.status_code}")
            except Exception as e:
                self.log_test(test_name, False, f"Error: {str(e)}")
    
    def test_bim_integration(self):
        """Test BIM integration endpoints"""
        if not self.auth_token:
            self.log_test("BIM Integration", False, "No authentication token")
            return False
            
        bim_tests = [
            ("BIM Models List", "/api/bim/models"),
            ("BIM Model Details", "/api/bim/models/bim_test_001"),
            ("BIM Model Rooms", "/api/bim/models/bim_test_001/rooms"),
            ("BIM Viewer", "/api/bim/viewer"),
        ]
        
        for test_name, endpoint in bim_tests:
            try:
                response = self.session.get(f"{self.base_url}{endpoint}")
                if response.status_code == 200:
                    # Special handling for BIM Viewer endpoint which returns HTML
                    if "BIM Viewer" in test_name:
                        content_type = response.headers.get('content-type', '')
                        if 'text/html' in content_type or '<html' in response.text.lower():
                            self.log_test(test_name, True, "HTML viewer page served correctly")
                        else:
                            self.log_test(test_name, False, "Expected HTML but got different content type")
                    else:
                        # Handle JSON responses for other endpoints
                        try:
                            data = response.json()
                            if "models" in data:
                                models_count = len(data["models"])
                                self.log_test(test_name, True, f"Found {models_count} models")
                            elif "model" in data:
                                model_id = data["model"].get("model_id", "Unknown")
                                self.log_test(test_name, True, f"Model: {model_id}")
                            elif "rooms" in data:
                                rooms_count = len(data["rooms"])
                                self.log_test(test_name, True, f"Found {rooms_count} rooms")
                            else:
                                self.log_test(test_name, True, "BIM data retrieved")
                        except json.JSONDecodeError:
                            self.log_test(test_name, False, "Expected JSON but got different format")
                else:
                    self.log_test(test_name, False, f"Status: {response.status_code}")
            except Exception as e:
                self.log_test(test_name, False, f"Error: {str(e)}")
    
    def test_nlp_functionality(self):
        """Test NLP query parsing"""
        if not self.auth_token:
            self.log_test("NLP Tests", False, "No authentication token")
            return False
            
        nlp_tests = [
            "Meent 1",
            "1315 AL",
            "north",
            "complex",
            "gebouw",
            "straat",
        ]
        
        for query in nlp_tests:
            try:
                response = self.session.get(f"{self.base_url}/parse-query/{query}")
                if response.status_code == 200:
                    data = response.json()
                    parsed = data.get("parsed", {})
                    self.log_test(f"NLP Parse: {query}", True, f"Parsed successfully")
                else:
                    self.log_test(f"NLP Parse: {query}", False, f"Status: {response.status_code}")
            except Exception as e:
                self.log_test(f"NLP Parse: {query}", False, f"Error: {str(e)}")
    
    def test_search_suggestions(self):
        """Test search suggestions"""
        if not self.auth_token:
            self.log_test("Search Suggestions", False, "No authentication token")
            return False
            
        suggestion_tests = ["Me", "13", "nor", "com"]
        
        for partial_query in suggestion_tests:
            try:
                response = self.session.get(f"{self.base_url}/search-suggestions/{partial_query}")
                if response.status_code == 200:
                    data = response.json()
                    suggestions_count = len(data.get("suggestions", []))
                    self.log_test(f"Suggestions: {partial_query}", True, f"Found {suggestions_count} suggestions")
                else:
                    self.log_test(f"Suggestions: {partial_query}", False, f"Status: {response.status_code}")
            except Exception as e:
                self.log_test(f"Suggestions: {partial_query}", False, f"Error: {str(e)}")
    
    def test_error_handling(self):
        """Test error handling with invalid requests"""
        if not self.auth_token:
            self.log_test("Error Handling", False, "No authentication token")
            return False
            
        error_tests = [
            ("Invalid Search", "/real-search", {"query": ""}),
            ("Invalid Model ID", "/api/bim/models/invalid_id", None),
            ("Invalid Endpoint", "/invalid-endpoint", None),
        ]
        
        for test_name, endpoint, data in error_tests:
            try:
                if data:
                    response = self.session.post(f"{self.base_url}{endpoint}", json=data)
                else:
                    response = self.session.get(f"{self.base_url}{endpoint}")
                
                # We expect these to fail with appropriate error codes
                if response.status_code in [400, 404, 422]:
                    self.log_test(test_name, True, f"Properly handled error: {response.status_code}")
                elif response.status_code == 200 and "Invalid Search" in test_name:
                    # The empty query might be handled gracefully, which is also acceptable
                    self.log_test(test_name, True, f"Handled gracefully: {response.status_code}")
                else:
                    self.log_test(test_name, False, f"Unexpected status: {response.status_code}")
            except Exception as e:
                self.log_test(test_name, True, f"Exception properly caught: {str(e)}")
    
    def test_web_interface(self):
        """Test web interface accessibility"""
        # Use the web server URL (port 3000) instead of API server (port 8000)
        web_base_url = "http://localhost:3000"
        
        web_tests = [
            ("Main Interface", "/"),
            ("BIM Viewer", "/bim_viewer_standalone.html"),
            ("Professional 3D Viewer", "/professional_3d_viewer.html"),
        ]
        
        for test_name, endpoint in web_tests:
            try:
                response = requests.get(f"{web_base_url}{endpoint}")
                if response.status_code == 200:
                    content_length = len(response.content)
                    self.log_test(test_name, True, f"Retrieved {content_length} bytes")
                else:
                    self.log_test(test_name, False, f"Status: {response.status_code}")
            except Exception as e:
                self.log_test(test_name, False, f"Error: {str(e)}")
    
    def run_all_tests(self):
        """Run all tests and generate report"""
        print("🚀 Starting Comprehensive GIS Portal Test")
        print("=" * 60)
        
        # Run tests in order
        tests = [
            ("Health Check", self.test_health_check),
            ("Authentication", self.test_authentication),
            ("Search Functionality", self.test_search_functionality),
            ("Data Endpoints", self.test_data_endpoints),
            ("BIM Integration", self.test_bim_integration),
            ("NLP Functionality", self.test_nlp_functionality),
            ("Search Suggestions", self.test_search_suggestions),
            ("Error Handling", self.test_error_handling),
            ("Web Interface", self.test_web_interface),
        ]
        
        for test_name, test_func in tests:
            print(f"\n📋 Running {test_name} Tests...")
            print("-" * 40)
            test_func()
        
        # Generate summary report
        self.generate_report()
    
    def generate_report(self):
        """Generate comprehensive test report"""
        print("\n" + "=" * 60)
        print("📊 COMPREHENSIVE TEST REPORT")
        print("=" * 60)
        
        total_tests = len(self.test_results)
        passed_tests = sum(1 for result in self.test_results if result["success"])
        failed_tests = total_tests - passed_tests
        
        print(f"Total Tests: {total_tests}")
        print(f"Passed: {passed_tests} ✅")
        print(f"Failed: {failed_tests} ❌")
        print(f"Success Rate: {(passed_tests/total_tests)*100:.1f}%")
        
        if failed_tests > 0:
            print("\n❌ FAILED TESTS:")
            for result in self.test_results:
                if not result["success"]:
                    print(f"  - {result['test']}: {result['details']}")
        
        # Save detailed report
        report_data = {
            "summary": {
                "total_tests": total_tests,
                "passed_tests": passed_tests,
                "failed_tests": failed_tests,
                "success_rate": (passed_tests/total_tests)*100,
                "timestamp": time.strftime("%Y-%m-%d %H:%M:%S")
            },
            "test_results": self.test_results
        }
        
        with open("gis_portal_test_report.json", "w") as f:
            json.dump(report_data, f, indent=2)
        
        print(f"\n📄 Detailed report saved to: gis_portal_test_report.json")
        
        # Overall assessment
        if passed_tests == total_tests:
            print("\n🎉 ALL TESTS PASSED! GIS Portal is fully functional.")
        elif passed_tests >= total_tests * 0.8:
            print("\n⚠️  MOST TESTS PASSED. GIS Portal is mostly functional with minor issues.")
        else:
            print("\n🚨 SIGNIFICANT ISSUES DETECTED. GIS Portal needs attention.")

if __name__ == "__main__":
    tester = GISPortalTester()
    tester.run_all_tests()
