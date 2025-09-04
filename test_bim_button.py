#!/usr/bin/env python3
"""
Quick test to check if BIM button is visible and provide solution
"""

import requests

def check_bim_button():
    print("🔍 Checking if BIM button is in the HTML...")
    
    try:
        response = requests.get("http://localhost:3000")
        html_content = response.text
        
        if "Open 3D BIM Viewer" in html_content:
            print("✅ BIM button is in the HTML!")
            print("✅ Web server is serving the updated file")
        else:
            print("❌ BIM button NOT found in HTML")
            print("❌ Web server might be serving old version")
            
        if "openBIMViewer" in html_content:
            print("✅ JavaScript function is present!")
        else:
            print("❌ JavaScript function missing!")
            
        # Check if the button section is there
        if "Data Layers" in html_content:
            print("✅ Data Layers section is present!")
        else:
            print("❌ Data Layers section missing!")
            
    except Exception as e:
        print(f"❌ Error checking HTML: {e}")

def provide_solution():
    print("\n" + "="*50)
    print("🎯 SOLUTION: Manual Steps to See BIM Button")
    print("="*50)
    
    print("\n1️⃣ **Clear Browser Cache Completely:**")
    print("   • Press Ctrl + Shift + Delete")
    print("   • Select 'All time' for time range")
    print("   • Check all boxes (cookies, cache, etc.)")
    print("   • Click 'Clear data'")
    
    print("\n2️⃣ **Hard Refresh the Page:**")
    print("   • Go to: http://localhost:3000")
    print("   • Press Ctrl + F5 (Windows) or Cmd + Shift + R (Mac)")
    print("   • Or hold Shift and click the refresh button")
    
    print("\n3️⃣ **Check Browser Console:**")
    print("   • Press F12 to open Developer Tools")
    print("   • Go to Console tab")
    print("   • Look for any red error messages")
    print("   • If you see errors, refresh the page")
    
    print("\n4️⃣ **Alternative: Direct URL Access:**")
    print("   • Try going directly to: http://localhost:3000/3d_viewer.html")
    print("   • This will open the 3D viewer directly")
    
    print("\n5️⃣ **If Still Not Working:**")
    print("   • Try a different browser (Chrome, Firefox, Edge)")
    print("   • Or try incognito/private browsing mode")
    
    print("\n6️⃣ **Manual Button Location:**")
    print("   • Login to the portal")
    print("   • Look at the bottom panel")
    print("   • Hover over it to expand if collapsed")
    print("   • Look for 'Data Layers' section on the right")
    print("   • The BIM button should be at the bottom of that section")
    print("   • It's a purple button with 🏗️ icon")

if __name__ == "__main__":
    check_bim_button()
    provide_solution()
