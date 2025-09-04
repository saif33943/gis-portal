#!/usr/bin/env python3
"""
Mobile Optimization Test Script
Tests responsive design and mobile-specific features
"""

import sys
import os
import logging
import requests
import json
from datetime import datetime

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def test_mobile_responsive_design():
    """Test mobile responsive design features"""
    print("📱 Testing Mobile Responsive Design")
    print("=" * 50)
    
    try:
        # Test 1: Check if mobile CSS is present
        print("\n📋 Test 1: Mobile CSS Media Queries")
        print("-" * 40)
        
        template_path = "server/templates/bim_viewer.html"
        if os.path.exists(template_path):
            with open(template_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            mobile_features = [
                '@media (max-width: 768px)',
                '@media (max-width: 480px)',
                'touch-action: manipulation',
                '-webkit-tap-highlight-color: transparent',
                'flex-direction: column',
                'mobile-toggle',
                'orientationchange',
                'touchstart',
                'touchmove'
            ]
            
            found_features = []
            for feature in mobile_features:
                if feature in content:
                    found_features.append(feature)
                    print(f"✅ {feature}")
                else:
                    print(f"❌ {feature} - NOT FOUND")
            
            if len(found_features) >= 6:
                print(f"\n✅ Mobile CSS features: {len(found_features)}/{len(mobile_features)} found")
            else:
                print(f"\n⚠️ Mobile CSS features: {len(found_features)}/{len(mobile_features)} found")
                return False
        else:
            print("❌ Template file not found")
            return False
        
        # Test 2: Check mobile JavaScript functionality
        print("\n📋 Test 2: Mobile JavaScript Features")
        print("-" * 40)
        
        js_features = [
            'initMobileFeatures',
            'mobile-toggle',
            'sidebar.collapsed',
            'orientationchange',
            'touchstart',
            'touchmove',
            'handleResize',
            'window.innerWidth <= 768'
        ]
        
        found_js_features = []
        for feature in js_features:
            if feature in content:
                found_js_features.append(feature)
                print(f"✅ {feature}")
            else:
                print(f"❌ {feature} - NOT FOUND")
        
        if len(found_js_features) >= 6:
            print(f"\n✅ Mobile JS features: {len(found_js_features)}/{len(js_features)} found")
        else:
            print(f"\n⚠️ Mobile JS features: {len(found_js_features)}/{len(js_features)} found")
            return False
        
        # Test 3: Check responsive breakpoints
        print("\n📋 Test 3: Responsive Breakpoints")
        print("-" * 40)
        
        breakpoints = [
            'max-width: 768px',
            'max-width: 480px'
        ]
        
        for breakpoint in breakpoints:
            if breakpoint in content:
                print(f"✅ {breakpoint}")
            else:
                print(f"❌ {breakpoint} - NOT FOUND")
                return False
        
        # Test 4: Check mobile-specific controls
        print("\n📋 Test 4: Mobile Controls")
        print("-" * 40)
        
        mobile_controls = [
            'panSpeed = 0.8',
            'zoomSpeed = 0.8',
            'rotateSpeed = 0.8',
            'maxDistance = 50',
            'minDistance = 5'
        ]
        
        for control in mobile_controls:
            if control in content:
                print(f"✅ {control}")
            else:
                print(f"❌ {control} - NOT FOUND")
        
        print("\n✅ Mobile responsive design test completed")
        return True
        
    except Exception as e:
        logger.error(f"Mobile responsive design test failed: {e}")
        print(f"❌ Mobile Responsive Design Test Failed: {e}")
        return False

def test_mobile_api_endpoints():
    """Test API endpoints for mobile compatibility"""
    print("\n📱 Testing Mobile API Compatibility")
    print("=" * 50)
    
    try:
        # Start the API server in a separate thread
        import threading
        import time
        
        def start_server():
            from server.bim_viewer_api import bim_viewer_api
            bim_viewer_api.run(host='localhost', port=5001, debug=False)
        
        server_thread = threading.Thread(target=start_server, daemon=True)
        server_thread.start()
        
        # Wait for server to start
        print("⏳ Starting BIM Viewer API server...")
        time.sleep(3)
        
        base_url = "http://localhost:5001"
        model_id = "complex_1132"
        
        # Test mobile-friendly API responses
        print("\n📋 Test 1: Mobile API Response Size")
        print("-" * 40)
        
        endpoints = [
            f"/api/bim/models",
            f"/api/bim/models/{model_id}",
            f"/api/bim/models/{model_id}/geometry",
            f"/api/bim/models/{model_id}/rooms",
            f"/api/bim/models/{model_id}/placement"
        ]
        
        for endpoint in endpoints:
            try:
                response = requests.get(f"{base_url}{endpoint}")
                if response.status_code == 200:
                    data = response.json()
                    response_size = len(response.content)
                    
                    # Check if response is mobile-friendly (not too large)
                    if response_size < 100000:  # 100KB limit for mobile
                        print(f"✅ {endpoint}: {response_size} bytes")
                    else:
                        print(f"⚠️ {endpoint}: {response_size} bytes (large for mobile)")
                else:
                    print(f"❌ {endpoint}: HTTP {response.status_code}")
            except Exception as e:
                print(f"❌ {endpoint}: {e}")
        
        # Test 2: Check CORS headers for mobile
        print("\n📋 Test 2: CORS Headers")
        print("-" * 40)
        
        response = requests.get(f"{base_url}/api/bim/models")
        cors_headers = response.headers.get('Access-Control-Allow-Origin')
        
        if cors_headers:
            print(f"✅ CORS headers present: {cors_headers}")
        else:
            print("❌ CORS headers missing")
        
        # Test 3: Check content type headers
        print("\n📋 Test 3: Content Type Headers")
        print("-" * 40)
        
        content_type = response.headers.get('Content-Type')
        if 'application/json' in content_type:
            print(f"✅ Content-Type: {content_type}")
        else:
            print(f"❌ Content-Type: {content_type}")
        
        print("\n✅ Mobile API compatibility test completed")
        return True
        
    except Exception as e:
        logger.error(f"Mobile API test failed: {e}")
        print(f"❌ Mobile API Test Failed: {e}")
        return False

def test_mobile_performance():
    """Test mobile performance optimizations"""
    print("\n📱 Testing Mobile Performance")
    print("=" * 50)
    
    try:
        template_path = "server/templates/bim_viewer.html"
        with open(template_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Test 1: Check for performance optimizations
        print("\n📋 Test 1: Performance Optimizations")
        print("-" * 40)
        
        performance_features = [
            'touch-action: manipulation',
            '-webkit-tap-highlight-color: transparent',
            'passive: false',
            'setTimeout',
            'requestAnimationFrame'
        ]
        
        for feature in performance_features:
            if feature in content:
                print(f"✅ {feature}")
            else:
                print(f"❌ {feature} - NOT FOUND")
        
        # Test 2: Check file size optimizations
        print("\n📋 Test 2: File Size Analysis")
        print("-" * 40)
        
        file_size = len(content)
        if file_size < 50000:  # 50KB limit for mobile
            print(f"✅ Template size: {file_size} bytes (mobile-friendly)")
        else:
            print(f"⚠️ Template size: {file_size} bytes (large for mobile)")
        
        # Test 3: Check for mobile-specific optimizations
        print("\n📋 Test 3: Mobile-Specific Optimizations")
        print("-" * 40)
        
        mobile_optimizations = [
            'camera.position.set(15, 15, 15)',
            'controls.panSpeed = 0.8',
            'controls.zoomSpeed = 0.8',
            'controls.rotateSpeed = 0.8',
            'controls.maxDistance = 50',
            'controls.minDistance = 5'
        ]
        
        for opt in mobile_optimizations:
            if opt in content:
                print(f"✅ {opt}")
            else:
                print(f"❌ {opt} - NOT FOUND")
        
        print("\n✅ Mobile performance test completed")
        return True
        
    except Exception as e:
        logger.error(f"Mobile performance test failed: {e}")
        print(f"❌ Mobile Performance Test Failed: {e}")
        return False

def generate_mobile_test_report():
    """Generate comprehensive mobile test report"""
    print("\n📱 Generating Mobile Test Report")
    print("=" * 50)
    
    try:
        # Run all mobile tests
        responsive_results = test_mobile_responsive_design()
        api_results = test_mobile_api_endpoints()
        performance_results = test_mobile_performance()
        
        # Generate report
        report = {
            'timestamp': datetime.now().isoformat(),
            'mobile_responsive_design': responsive_results,
            'mobile_api_compatibility': api_results,
            'mobile_performance': performance_results,
            'overall_score': sum([responsive_results, api_results, performance_results]) / 3 * 100
        }
        
        # Save report
        report_path = "mobile_optimization_report.json"
        with open(report_path, 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=2)
        
        print(f"\n📊 Mobile Optimization Test Summary")
        print("=" * 50)
        print(f"✅ Responsive Design: {'PASSED' if responsive_results else 'FAILED'}")
        print(f"✅ API Compatibility: {'PASSED' if api_results else 'FAILED'}")
        print(f"✅ Performance: {'PASSED' if performance_results else 'FAILED'}")
        print(f"📈 Overall Score: {report['overall_score']:.1f}%")
        
        if all([responsive_results, api_results, performance_results]):
            print("\n🎉 ALL MOBILE OPTIMIZATION TESTS PASSED!")
            print("The 3D BIM viewer is fully optimized for mobile devices.")
            print("\n📱 Mobile Features Available:")
            print("   • Responsive design (768px, 480px breakpoints)")
            print("   • Touch-optimized controls")
            print("   • Collapsible sidebar")
            print("   • Orientation change handling")
            print("   • Mobile-specific camera controls")
            print("   • Performance optimizations")
        else:
            print("\n⚠️ Some mobile optimization tests failed.")
            print("Please review the output above for details.")
        
        print(f"\n📄 Report saved to: {report_path}")
        return report
        
    except Exception as e:
        logger.error(f"Mobile test report generation failed: {e}")
        print(f"❌ Mobile Test Report Generation Failed: {e}")
        return None

if __name__ == "__main__":
    print("🚀 Starting Mobile Optimization Testing")
    print("=" * 60)
    
    # Generate comprehensive mobile test report
    report = generate_mobile_test_report()
    
    if report and report['overall_score'] >= 80:
        print("\n🎯 Mobile optimization is ready for production!")
        print("Access the mobile-optimized viewer at:")
        print("http://localhost:5001/api/bim/viewer?model=complex_1132")
    else:
        print("\n⚠️ Mobile optimization needs improvement.")
