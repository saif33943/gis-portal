#!/usr/bin/env python3
"""
Test script to check file detection in sample_data directory
"""

import os

def test_file_detection():
    print("🔍 Testing File Detection in sample_data/")
    print("=" * 50)
    
    sample_data_dir = "sample_data"
    
    if not os.path.exists(sample_data_dir):
        print(f"❌ Directory not found: {sample_data_dir}")
        return
    
    # Test PAND files
    print("\n🏗️  PAND Files:")
    pand_files = [f for f in os.listdir(sample_data_dir) if f.endswith('.json') and 'pand' in f.lower()]
    for filename in pand_files:
        filepath = os.path.join(sample_data_dir, filename)
        size = os.path.getsize(filepath)
        print(f"   ✅ {filename} ({size:,} bytes)")
    
    # Test VHE files
    print("\n🏠 VHE Files:")
    vhe_files = [f for f in os.listdir(sample_data_dir) if f.endswith('.json') and 'vhe' in f.lower()]
    for filename in vhe_files:
        filepath = os.path.join(sample_data_dir, filename)
        size = os.path.getsize(filepath)
        print(f"   ✅ {filename} ({size:,} bytes)")
    
    # Test CSV files
    print("\n📊 CSV Files:")
    csv_files = [f for f in os.listdir(sample_data_dir) if f.endswith('.csv')]
    for filename in csv_files:
        filepath = os.path.join(sample_data_dir, filename)
        size = os.path.getsize(filepath)
        print(f"   ✅ {filename} ({size:,} bytes)")
    
    # Test bouwblok files
    print("\n🏘️  Bouwblok Files:")
    bouwblok_files = [f for f in os.listdir(sample_data_dir) if f.endswith('.json') and 'bouwblok' in f.lower()]
    for filename in bouwblok_files:
        filepath = os.path.join(sample_data_dir, filename)
        size = os.path.getsize(filepath)
        print(f"   ✅ {filename} ({size:,} bytes)")
    
    # Test complex files
    print("\n🏢 Complex Files:")
    complex_files = [f for f in os.listdir(sample_data_dir) if f.endswith('.json') and 'complex' in f.lower()]
    for filename in complex_files:
        filepath = os.path.join(sample_data_dir, filename)
        size = os.path.getsize(filepath)
        print(f"   ✅ {filename} ({size:,} bytes)")
    
    print(f"\n📈 Summary:")
    print(f"   PAND files: {len(pand_files)}")
    print(f"   VHE files: {len(vhe_files)}")
    print(f"   CSV files: {len(csv_files)}")
    print(f"   Bouwblok files: {len(bouwblok_files)}")
    print(f"   Complex files: {len(complex_files)}")

if __name__ == "__main__":
    test_file_detection()
