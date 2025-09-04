#!/usr/bin/env python3
"""
Analyze VHE Data - Count Unique Street Names
"""

import psycopg2
import json
from typing import List, Dict, Any
from collections import Counter

class VHEAnalyzer:
    def __init__(self, db_url: str = "postgresql://gis:gis@postgis:5432/gis"):
        self.db_url = db_url
        self.connection = None
        
    def connect(self):
        """Connect to the database"""
        try:
            self.connection = psycopg2.connect(self.db_url)
            print("✅ Connected to database successfully")
            return True
        except Exception as e:
            print(f"❌ Failed to connect to database: {e}")
            return False
    
    def disconnect(self):
        """Disconnect from the database"""
        if self.connection:
            self.connection.close()
            print("✅ Disconnected from database")
    
    def execute_query(self, query: str, params: tuple = None) -> List[Dict[str, Any]]:
        """Execute a query and return results"""
        try:
            with self.connection.cursor() as cursor:
                cursor.execute(query, params)
                if query.strip().upper().startswith('SELECT'):
                    columns = [desc[0] for desc in cursor.description]
                    results = [dict(zip(columns, row)) for row in cursor.fetchall()]
                    return results
                else:
                    self.connection.commit()
                    return []
        except Exception as e:
            print(f"❌ Query execution failed: {e}")
            self.connection.rollback()
            return []
    
    def analyze_vhe_streets(self):
        """Analyze VHE data for unique street names"""
        print("🔍 Analyzing VHE data for unique street names...")
        
        # First, let's see the structure of VHE data
        print("\n📊 VHE Data Structure Analysis:")
        
        # Check if we have VHE data in the database
        vhe_count = self.execute_query("SELECT COUNT(*) as count FROM vbo_objects")[0]['count']
        print(f"   Total VBO objects: {vhe_count}")
        
        # Get sample VHE records to understand the structure
        sample_vhe = self.execute_query("SELECT * FROM vbo_objects LIMIT 3")
        if sample_vhe:
            print("\n📋 Sample VHE record structure:")
            for key, value in sample_vhe[0].items():
                print(f"   {key}: {type(value).__name__}")
        
        # Extract street names from address field
        print("\n🏠 Extracting street names from addresses...")
        
        # Get all addresses and extract street names
        addresses = self.execute_query("SELECT DISTINCT address FROM vbo_objects WHERE address IS NOT NULL")
        
        street_names = []
        for record in addresses:
            address = record['address']
            if address:
                # Extract street name (everything before the first number or comma)
                import re
                # Remove house numbers and postal codes
                street_name = re.sub(r'\s+\d+.*$', '', address.strip())
                street_name = re.sub(r',.*$', '', street_name.strip())
                if street_name:
                    street_names.append(street_name)
        
        # Count unique street names
        unique_streets = list(set(street_names))
        street_counts = Counter(street_names)
        
        print(f"\n📊 Street Name Analysis Results:")
        print(f"   Total unique street names: {len(unique_streets)}")
        print(f"   Total address records processed: {len(addresses)}")
        
        # Show top 10 most common streets
        print(f"\n🏆 Top 10 Most Common Streets:")
        for street, count in street_counts.most_common(10):
            print(f"   {street}: {count} addresses")
        
        # Show all unique street names
        print(f"\n📋 All Unique Street Names ({len(unique_streets)} total):")
        for i, street in enumerate(sorted(unique_streets), 1):
            print(f"   {i:3d}. {street}")
        
        return {
            'total_unique_streets': len(unique_streets),
            'total_addresses': len(addresses),
            'street_counts': dict(street_counts),
            'unique_streets': unique_streets
        }
    
    def analyze_real_vhe_data(self):
        """Analyze real VHE data from the API"""
        print("\n🔍 Analyzing Real VHE Data from API...")
        
        import requests
        
        # Login to get token
        login_response = requests.post("http://localhost:8000/login", 
                                     data={"username": "admin", "password": "admin123"})
        if login_response.status_code != 200:
            print("❌ Failed to login")
            return
        
        token = login_response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        
        # Get real VHE data
        vhe_response = requests.get("http://localhost:8000/real-vhe-data", headers=headers)
        if vhe_response.status_code != 200:
            print("❌ Failed to get VHE data")
            return
        
        vhe_data = vhe_response.json()
        features = vhe_data.get('features', [])
        
        print(f"   Total VHE features: {len(features)}")
        
        # Extract street names from properties
        street_names = []
        for feature in features:
            properties = feature.get('properties', {})
            address = properties.get('address', '')
            if address:
                # Extract street name
                import re
                street_name = re.sub(r'\s+\d+.*$', '', address.strip())
                street_name = re.sub(r',.*$', '', street_name.strip())
                if street_name:
                    street_names.append(street_name)
        
        unique_streets = list(set(street_names))
        street_counts = Counter(street_names)
        
        print(f"\n📊 Real VHE Data Analysis:")
        print(f"   Total unique street names: {len(unique_streets)}")
        print(f"   Total VHE features with addresses: {len(street_names)}")
        
        # Show top 10 most common streets
        print(f"\n🏆 Top 10 Most Common Streets in Real VHE Data:")
        for street, count in street_counts.most_common(10):
            print(f"   {street}: {count} addresses")
        
        # Show all unique street names
        print(f"\n📋 All Unique Street Names in Real VHE Data ({len(unique_streets)} total):")
        for i, street in enumerate(sorted(unique_streets), 1):
            print(f"   {i:3d}. {street}")
        
        return {
            'total_unique_streets': len(unique_streets),
            'total_vhe_features': len(features),
            'street_counts': dict(street_counts),
            'unique_streets': unique_streets
        }

def main():
    """Main function"""
    print("🔍 VHE Street Name Analysis Tool")
    print("=" * 50)
    
    analyzer = VHEAnalyzer()
    
    if not analyzer.connect():
        print("❌ Cannot connect to database. Make sure the GIS portal is running.")
        return
    
    try:
        # Analyze database VHE data
        db_results = analyzer.analyze_vhe_streets()
        
        # Analyze real VHE data from API
        api_results = analyzer.analyze_real_vhe_data()
        
        print("\n" + "=" * 50)
        print("📋 SUMMARY")
        print("=" * 50)
        print(f"Database VHE Data: {db_results['total_unique_streets']} unique streets")
        print(f"API VHE Data: {api_results['total_unique_streets']} unique streets")
        
        if db_results['total_unique_streets'] > 0:
            print(f"\n🎯 ANSWER: There are {db_results['total_unique_streets']} unique street names in the VHE data")
        else:
            print(f"\n🎯 ANSWER: There are {api_results['total_unique_streets']} unique street names in the VHE data")
        
    except Exception as e:
        print(f"❌ Error during analysis: {e}")
    finally:
        analyzer.disconnect()

if __name__ == "__main__":
    main()
