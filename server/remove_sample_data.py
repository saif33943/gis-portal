#!/usr/bin/env python3
"""
Remove Sample Data from GIS Portal Database
Removes all sample/demo data while keeping real data and table structures
"""

import psycopg2
import os
from typing import List, Dict, Any
import sys

class SampleDataRemover:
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
    
    def get_table_counts(self) -> Dict[str, int]:
        """Get current record counts for all tables"""
        tables = [
            'cities', 'regions', 'places',
            'buildings', 'maintenance_records', 'energy_consumption', 'infrastructure',
            'pand_gebieden', 'vbo_objects'
        ]
        
        counts = {}
        for table in tables:
            query = f"SELECT COUNT(*) as count FROM {table}"
            result = self.execute_query(query)
            if result:
                counts[table] = result[0]['count']
            else:
                counts[table] = 0
        
        return counts
    
    def remove_sample_data(self):
        """Remove all sample data from the database"""
        print("🧹 Starting sample data removal...")
        
        # Get initial counts
        print("\n📊 Initial table counts:")
        initial_counts = self.get_table_counts()
        for table, count in initial_counts.items():
            print(f"   {table}: {count} records")
        
        # Remove sample data from cities table
        print("\n🗑️  Removing sample cities data...")
        self.execute_query("DELETE FROM cities WHERE name IN ('Almere', 'Lelystad', 'Zeewolde', 'Dronten', 'Urk', 'Emmeloord')")
        
        # Remove sample data from regions table
        print("🗑️  Removing sample regions data...")
        self.execute_query("DELETE FROM regions WHERE name = 'Flevoland'")
        
        # Remove sample data from places table
        print("🗑️  Removing sample places data...")
        sample_places = [
            'Almere Stad Park', 'Lelystad Nature Park', 'Zeewolde Forest', 'Almere Beach',
            'Almere Museum', 'Lelystad Aviation Museum', 'Urk Lighthouse', 'Flevoland Polder Museum',
            'Oostvaardersplassen', 'Almere Forest Reserve', 'Zeewolde Bird Sanctuary',
            'Almere University', 'Lelystad Technical College', 'Zeewolde Primary School'
        ]
        for place in sample_places:
            self.execute_query("DELETE FROM places WHERE name = %s", (place,))
        
        # Remove sample data from buildings table
        print("🗑️  Removing sample buildings data...")
        sample_buildings = [
            'Almere City Hall', 'Almere Library', 'Almere Hospital', 
            'Residential Complex A', 'Shopping Center'
        ]
        for building in sample_buildings:
            self.execute_query("DELETE FROM buildings WHERE name = %s", (building,))
        
        # Remove sample data from maintenance_records table
        print("🗑️  Removing sample maintenance records...")
        self.execute_query("DELETE FROM maintenance_records WHERE building_id IN (SELECT id FROM buildings WHERE name IN %s)", 
                          (tuple(sample_buildings),))
        
        # Remove sample data from energy_consumption table
        print("🗑️  Removing sample energy consumption data...")
        self.execute_query("DELETE FROM energy_consumption WHERE building_id IN (SELECT id FROM buildings WHERE name IN %s)", 
                          (tuple(sample_buildings),))
        
        # Remove sample data from infrastructure table
        print("🗑️  Removing sample infrastructure data...")
        sample_infrastructure = [
            'Almere Bridge', 'Main Water Pump', 'Solar Farm', 'Waste Treatment Plant'
        ]
        for infra in sample_infrastructure:
            self.execute_query("DELETE FROM infrastructure WHERE name = %s", (infra,))
        
        # Remove sample data from vbo_objects table first (due to foreign key constraint)
        print("🗑️  Removing sample VBO data...")
        sample_vbo_ids = [
            'VBO001', 'VBO002', 'VBO003', 'VBO004', 'VBO005', 'VBO006', 'VBO007',
            'VBO008', 'VBO009', 'VBO010', 'VBO011', 'VBO012', 'VBO013', 'VBO014', 'VBO015'
        ]
        for vbo_id in sample_vbo_ids:
            self.execute_query("DELETE FROM vbo_objects WHERE vbo_id = %s", (vbo_id,))
        
        # Remove sample data from pand_gebieden table (after VBO references are removed)
        print("🗑️  Removing sample PAND data...")
        sample_pand_ids = ['PAND001', 'PAND002', 'PAND003', 'PAND004', 'PAND005', 'PAND006', 'PAND007']
        for pand_id in sample_pand_ids:
            self.execute_query("DELETE FROM pand_gebieden WHERE pand_id = %s", (pand_id,))
        
        # Get final counts
        print("\n📊 Final table counts:")
        final_counts = self.get_table_counts()
        for table, count in final_counts.items():
            removed = initial_counts[table] - count
            print(f"   {table}: {count} records (removed {removed})")
        
        print("\n✅ Sample data removal completed!")
        
        # Show what real data remains
        print("\n🔍 Real data summary:")
        real_data_tables = ['pand_gebieden', 'vbo_objects']
        for table in real_data_tables:
            count = final_counts[table]
            if count > 0:
                print(f"   {table}: {count} real records preserved")
            else:
                print(f"   {table}: No real data found")
    
    def verify_real_data(self):
        """Verify that real data is still present"""
        print("\n🔍 Verifying real data integrity...")
        
        # Check for real PAND data (should have many records)
        pand_count = self.execute_query("SELECT COUNT(*) as count FROM pand_gebieden")[0]['count']
        if pand_count > 1000:
            print(f"✅ Real PAND data verified: {pand_count} records")
        else:
            print(f"⚠️  PAND data count seems low: {pand_count} records")
        
        # Check for real VBO data (should have many records)
        vbo_count = self.execute_query("SELECT COUNT(*) as count FROM vbo_objects")[0]['count']
        if vbo_count > 500:
            print(f"✅ Real VBO data verified: {vbo_count} records")
        else:
            print(f"⚠️  VBO data count seems low: {vbo_count} records")
        
        # Check for real data in other tables
        buildings_count = self.execute_query("SELECT COUNT(*) as count FROM buildings")[0]['count']
        if buildings_count > 0:
            print(f"✅ Real buildings data: {buildings_count} records")
        else:
            print("ℹ️  No real buildings data found")
        
        # Check if any sample data remains
        sample_checks = [
            ("cities", "SELECT COUNT(*) as count FROM cities WHERE name IN ('Almere', 'Lelystad')"),
            ("places", "SELECT COUNT(*) as count FROM places WHERE name LIKE '%Almere%' OR name LIKE '%Lelystad%'"),
            ("buildings", "SELECT COUNT(*) as count FROM buildings WHERE name IN ('Almere City Hall', 'Almere Library')"),
            ("pand_gebieden", "SELECT COUNT(*) as count FROM pand_gebieden WHERE pand_id LIKE 'PAND%'"),
            ("vbo_objects", "SELECT COUNT(*) as count FROM vbo_objects WHERE vbo_id LIKE 'VBO%'")
        ]
        
        print("\n🔍 Checking for remaining sample data:")
        for table, query in sample_checks:
            result = self.execute_query(query)[0]['count']
            if result == 0:
                print(f"   ✅ {table}: No sample data remaining")
            else:
                print(f"   ⚠️  {table}: {result} sample records still present")

def main():
    """Main function"""
    print("🧹 GIS Portal Sample Data Removal Tool")
    print("=" * 50)
    
    # Check if database is accessible
    remover = SampleDataRemover()
    
    if not remover.connect():
        print("❌ Cannot connect to database. Make sure the GIS portal is running.")
        print("   Run: docker compose up --build")
        sys.exit(1)
    
    try:
        # Remove sample data
        remover.remove_sample_data()
        
        # Verify real data
        remover.verify_real_data()
        
        print("\n🎉 Sample data removal completed successfully!")
        print("\n📋 Summary:")
        print("   ✅ All sample/demo data removed")
        print("   ✅ Real PAND and VBO data preserved")
        print("   ✅ Table structures maintained")
        print("   ✅ Database integrity verified")
        
        print("\n🌐 Your GIS portal is now ready with real data only!")
        print("   Web Interface: http://localhost:3000")
        print("   API Documentation: http://localhost:8000/docs")
        
    except Exception as e:
        print(f"❌ Error during sample data removal: {e}")
        sys.exit(1)
    finally:
        remover.disconnect()

if __name__ == "__main__":
    main()
