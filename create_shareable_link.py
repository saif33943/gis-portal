#!/usr/bin/env python3
"""
Generate shareable links for GIS Portal
"""

import requests
import json
import time
from datetime import datetime, timedelta

def create_shareable_link():
    """Create a temporary shareable link"""
    
    print("Creating shareable link...")
    
    # For now, show local network options
    print("\nLocal Network Sharing:")
    print("   If your friend is on the same WiFi/network:")
    print("   Frontend: http://192.168.100.217:3000")
    print("   API: http://192.168.100.217:8000")
    print("   Login: admin/admin123")
    
    print("\nExternal Sharing Options:")
    print("   1. Use ngrok: ngrok http 3000")
    print("   2. Use localtunnel: npx localtunnel --port 3000")
    print("   3. Deploy to cloud (see DEPLOYMENT_GUIDE.md)")
    
    print("\nQuick Test Commands:")
    print("   # Test if accessible locally:")
    print("   curl http://localhost:3000")
    print("   curl http://localhost:8000/health")
    
    print("\nSetup Instructions for Friend:")
    print("   1. Open the provided URL in browser")
    print("   2. Login with: admin / admin123")
    print("   3. Try these search queries:")
    print("      - Oevergriend")
    print("      - 1356EC")
    print("      - Almere")
    print("      - Complex 1120+1272")
    print("      - Bouwblok 1120")

if __name__ == "__main__":
    create_shareable_link()
