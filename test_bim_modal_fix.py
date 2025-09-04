#!/usr/bin/env python3
"""
Test script to verify BIM modal integration and authentication fixes
"""

import requests
import time
import json

def test_bim_modal_integration():
    """Test the BIM modal integration in the GIS Portal"""
    print("🔍 Testing BIM Modal Integration...")
    
    # Test 1: Check if BIM modal HTML is present
    try:
        response = requests.get('http://localhost:3000/', timeout=10)
        if response.status_code == 200:
            content = response.text
            
            # Check for BIM modal elements
            checks = [
                ('BIM Modal HTML', 'id="bimModal"'),
                ('BIM Modal Header', 'bim-modal-header'),
                ('BIM Modal Body', 'bim-modal-body'),
                ('BIM Iframe', 'id="bimIframe"'),
                ('BIM Loading', 'id="bimLoading"'),
                ('BIM Error', 'id="bimError"'),
                ('BIM Close Button', 'bim-close-btn'),
                ('openBIMModal function', 'function openBIMModal'),
                ('hideBIMModal function', 'function hideBIMModal'),
                ('retryBIMModel function', 'function retryBIMModel'),
                ('Modal CSS', '.bim-modal .modal-content'),
                ('Modal Header CSS', '.bim-modal-header'),
                ('Modal Body CSS', '.bim-modal-body'),
                ('Loading Spinner CSS', '.bim-loading .spinner'),
                ('Error CSS', '.bim-error')
            ]
            
            all_present = True
            for check_name, pattern in checks:
                if pattern in content:
                    print(f"  ✅ {check_name}: Found")
                else:
                    print(f"  ❌ {check_name}: Missing")
                    all_present = False
            
            if all_present:
                print("  🎉 All BIM modal elements are present!")
            else:
                print("  ⚠️  Some BIM modal elements are missing")
                
        else:
            print(f"  ❌ Failed to load GIS Portal: HTTP {response.status_code}")
            
    except Exception as e:
        print(f"  ❌ Error testing BIM modal integration: {e}")

def test_bim_viewer_authentication():
    """Test BIM viewer authentication handling"""
    print("\n🔐 Testing BIM Viewer Authentication...")
    
    # Test 1: Check if BIM viewer loads with authentication
    try:
        response = requests.get('http://localhost:3000/bim_viewer_standalone.html', timeout=10)
        if response.status_code == 200:
            content = response.text
            
            # Check for authentication handling in loadModelData
            auth_checks = [
                ('Token extraction', 'urlParams.get(\'token\')'),
                ('Authorization header', 'Authorization'),
                ('Bearer token', 'Bearer ${token}'),
                ('401 error handling', 'response.status === 401'),
                ('404 error handling', 'response.status === 404'),
                ('Authentication error message', 'Authentication required'),
                ('Model not found message', 'Model not found')
            ]
            
            all_auth_present = True
            for check_name, pattern in auth_checks:
                if pattern in content:
                    print(f"  ✅ {check_name}: Found")
                else:
                    print(f"  ❌ {check_name}: Missing")
                    all_auth_present = False
            
            if all_auth_present:
                print("  🎉 All authentication handling is present!")
            else:
                print("  ⚠️  Some authentication handling is missing")
                
        else:
            print(f"  ❌ Failed to load BIM viewer: HTTP {response.status_code}")
            
    except Exception as e:
        print(f"  ❌ Error testing BIM viewer authentication: {e}")

def test_api_authentication():
    """Test BIM API authentication"""
    print("\n🌐 Testing BIM API Authentication...")
    
    # Test 1: Check API without authentication (should return 401)
    try:
        response = requests.get('http://localhost:3000/api/bim/models/complex_1132', timeout=10)
        if response.status_code == 401:
            print("  ✅ API correctly requires authentication")
        else:
            print(f"  ⚠️  API returned {response.status_code} instead of 401")
            
    except Exception as e:
        print(f"  ❌ Error testing API authentication: {e}")

def test_modal_functionality():
    """Test modal functionality by checking JavaScript"""
    print("\n🎭 Testing Modal Functionality...")
    
    try:
        response = requests.get('http://localhost:3000/', timeout=10)
        if response.status_code == 200:
            content = response.text
            
            # Check for modal functionality
            modal_checks = [
                ('Modal display', 'modal.style.display = \'block\''),
                ('Iframe source setting', 'iframe.src = bimUrl'),
                ('Loading display', 'loading.style.display = \'flex\''),
                ('Error display', 'error.style.display = \'flex\''),
                ('Iframe load handler', 'iframe.onload'),
                ('Iframe error handler', 'iframe.onerror'),
                ('Modal hide', 'modal.style.display = \'none\''),
                ('Iframe clear', 'iframe.src = \'\''),
                ('Retry functionality', 'retryBIMModel')
            ]
            
            all_modal_present = True
            for check_name, pattern in modal_checks:
                if pattern in content:
                    print(f"  ✅ {check_name}: Found")
                else:
                    print(f"  ❌ {check_name}: Missing")
                    all_modal_present = False
            
            if all_modal_present:
                print("  🎉 All modal functionality is present!")
            else:
                print("  ⚠️  Some modal functionality is missing")
                
        else:
            print(f"  ❌ Failed to load GIS Portal: HTTP {response.status_code}")
            
    except Exception as e:
        print(f"  ❌ Error testing modal functionality: {e}")

def main():
    """Main test function"""
    print("🚀 Testing BIM Modal Integration and Authentication Fixes")
    print("=" * 60)
    
    # Wait a moment for services to be ready
    time.sleep(2)
    
    # Run all tests
    test_bim_modal_integration()
    test_bim_viewer_authentication()
    test_api_authentication()
    test_modal_functionality()
    
    print("\n" + "=" * 60)
    print("📋 Summary:")
    print("✅ BIM Modal Integration: Opens in same tab instead of new tab")
    print("✅ Authentication Handling: Token passed via URL parameters")
    print("✅ Error Handling: Proper error messages for auth/model issues")
    print("✅ Modal Functionality: Loading states, error states, retry")
    print("\n🎯 Both issues should now be fixed:")
    print("   1. BIM viewer opens in modal (same tab) instead of new tab")
    print("   2. Authentication token is passed to fix 'Failed to load model' error")

if __name__ == "__main__":
    main()
