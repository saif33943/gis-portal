#!/usr/bin/env python3
"""
Process 1132.ifc file using the IFC upload system
"""

import os
import sys
import logging
from pathlib import Path

# Add server directory to path for imports
sys.path.append('server')

from ifc_upload_processor import IFCUploadProcessor

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def process_1132_ifc():
    """Process the 1132.ifc file from sample_data"""
    
    # Initialize the IFC upload processor
    processor = IFCUploadProcessor()
    
    # Path to the IFC file
    ifc_file_path = Path("sample_data/1132.ifc")
    
    if not ifc_file_path.exists():
        logger.error(f"IFC file not found: {ifc_file_path}")
        return False
    
    logger.info(f"Processing IFC file: {ifc_file_path}")
    logger.info(f"File size: {ifc_file_path.stat().st_size / (1024*1024):.2f} MB")
    
    try:
        # Process the IFC file
        result = processor.process_ifc_upload(
            uploaded_file_path=str(ifc_file_path),
            model_name="1132 Building Model",
            building_name="1132 Building",
            description="Professional BIM model for building 1132 - processed via direct IFC upload system"
        )
        
        if result.get("success"):
            logger.info("✅ IFC processing completed successfully!")
            logger.info(f"Model ID: {result.get('model_id')}")
            logger.info(f"Model Name: {result.get('model_name')}")
            logger.info(f"Building Name: {result.get('building_name')}")
            logger.info(f"Total Elements: {result.get('total_elements')}")
            logger.info(f"Total Floors: {result.get('total_floors')}")
            logger.info(f"Dimensions: {result.get('dimensions')}")
            logger.info(f"Web Model Path: {result.get('web_model_path')}")
            logger.info(f"Materials: {len(result.get('materials', []))} materials found")
            
            # Check if web model file was created
            web_model_path = Path(result.get('web_model_path'))
            if web_model_path.exists():
                logger.info(f"✅ Web model file created: {web_model_path}")
                logger.info(f"Web model size: {web_model_path.stat().st_size / 1024:.2f} KB")
            else:
                logger.warning(f"⚠️ Web model file not found: {web_model_path}")
            
            return True
        else:
            logger.error(f"❌ IFC processing failed: {result.get('error')}")
            return False
            
    except Exception as e:
        logger.error(f"❌ Error processing IFC file: {e}")
        return False

def check_processing_results():
    """Check the results of processing"""
    
    logger.info("\n" + "="*50)
    logger.info("CHECKING PROCESSING RESULTS")
    logger.info("="*50)
    
    # Check if directories exist
    directories = [
        "uploads/ifc",
        "web_models", 
        "processed_models"
    ]
    
    for dir_path in directories:
        path = Path(dir_path)
        if path.exists():
            logger.info(f"✅ Directory exists: {dir_path}")
            # List files in directory
            files = list(path.glob("*"))
            if files:
                logger.info(f"   Files: {len(files)} files found")
                for file in files[:5]:  # Show first 5 files
                    logger.info(f"   - {file.name}")
                if len(files) > 5:
                    logger.info(f"   ... and {len(files) - 5} more files")
            else:
                logger.info(f"   Directory is empty")
        else:
            logger.warning(f"⚠️ Directory missing: {dir_path}")
    
    # Check for specific 1132 files
    specific_files = [
        "uploads/ifc/1132.ifc",
        "web_models/1132_building_model.json"
    ]
    
    for file_path in specific_files:
        path = Path(file_path)
        if path.exists():
            logger.info(f"✅ File exists: {file_path}")
            logger.info(f"   Size: {path.stat().st_size / 1024:.2f} KB")
        else:
            logger.warning(f"⚠️ File missing: {file_path}")

if __name__ == "__main__":
    logger.info("🚀 Starting 1132.ifc processing...")
    
    # Process the IFC file
    success = process_1132_ifc()
    
    if success:
        logger.info("\n🎉 1132.ifc processing completed successfully!")
        logger.info("The model is now available in the 3D BIM viewer.")
        logger.info("You can access it through the web interface at: http://localhost:8000")
        logger.info("Look for the '🏗️ 3D BIM Viewer' button or use the '📁 Upload IFC' feature.")
    else:
        logger.error("\n💥 1132.ifc processing failed!")
        logger.error("Please check the error messages above and try again.")
    
    # Check results
    check_processing_results()
    
    logger.info("\n" + "="*50)
    logger.info("PROCESSING COMPLETE")
    logger.info("="*50)
