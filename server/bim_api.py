#!/usr/bin/env python3
"""
BIM API Endpoints for GIS Portal
Provides API endpoints for 3D BIM visualization
"""

from fastapi import APIRouter, HTTPException, Depends, UploadFile, File
from fastapi.responses import FileResponse, HTMLResponse
from typing import List, Dict, Optional, Any
from pydantic import BaseModel
import os
import json
from datetime import datetime

from auth import get_current_active_user, User
from bim_integration import bim_integration
from bim_model_processor import bim_processor
from ifc_upload_processor import ifc_upload_processor

router = APIRouter(prefix="/api", tags=["BIM"])

# Pydantic models for API requests/responses
class BIMModelInfo(BaseModel):
    model_id: str
    model_name: str
    building_name: str
    total_rooms: int
    total_floors: int
    model_version: str
    created_date: datetime
    last_updated: datetime

class VHEBIMData(BaseModel):
    vhe_id: str
    bim_model_id: str
    room_id: str
    floor_level: int
    room_name: str
    room_type: str
    area_sqm: float
    volume_cubic_m: float
    gltf_file_path: Optional[str] = None

class DocumentInfo(BaseModel):
    id: int
    vhe_id: str
    document_type: str
    file_name: str
    file_size: int
    mime_type: str
    upload_date: datetime
    description: Optional[str] = None

class RoomSearchRequest(BaseModel):
    vhe_id: Optional[str] = None
    room_type: Optional[str] = None
    floor_level: Optional[int] = None
    building_model: Optional[str] = None

# Compatibility endpoints for bim_viewer_standalone.html
@router.get("/bim/models")
async def get_bim_models_compat(current_user: User = Depends(get_current_active_user)):
    """Compatibility endpoint for bim_viewer_standalone.html - Get all available BIM models"""
    try:
        models = bim_integration.get_all_bim_models()
        
        # Transform to expected format
        transformed_models = []
        for model in models:
            model_id = model.get('model_id')
            if model_id:
                transformed_models.append({
                    'model_id': model_id,
                    'complex_id': model_id.replace('complex_', '') if model_id.startswith('complex_') else model_id,
                    'model_name': model.get('model_name'),
                    'building_name': model.get('building_name'),
                    'status': 'web_ready',  # Assume ready if in database
                    'last_updated': model.get('updated_at').isoformat() if model.get('updated_at') else None,
                    'coordinates': None,  # Will be loaded from web model
                    'has_viewer_config': True
                })
        
        return {
            'success': True,
            'models': transformed_models,
            'count': len(transformed_models)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving BIM models: {str(e)}")

@router.get("/bim/models/{model_id}")
async def get_bim_model_compat(model_id: str, current_user: User = Depends(get_current_active_user)):
    """Compatibility endpoint for bim_viewer_standalone.html - Get specific BIM model data"""
    try:
        # First try to get from the new bim_models table
        models = bim_integration.get_all_bim_models()
        print(f"DEBUG: All models: {models}")
        print(f"DEBUG: Looking for model_id: {model_id}")
        
        # Simple model lookup - we only have one model now
        model = next((m for m in models if m['model_id'] == model_id), None)
        print(f"DEBUG: Found model: {model}")
        
        if not model:
            raise HTTPException(status_code=404, detail="BIM model not found")
        
        # Try to load web model file
        web_model_data = {}
        web_model_path = None
        
        # Check if web model file exists
        # Simplified path checking - we only have one model now
        possible_paths = [
            model.get('web_model_path'),  # Use the path from database (primary)
            f"web_models/1132_web.json",  # Direct path to the 1132.ifc model
            f"web_models/{model_id}_web_model.json",  # Generic fallback
            f"converted_models/{model_id}_web_model.json",  # Last resort
        ]
        
        # Add gltf path only if it exists
        gltf_path = model.get('gltf_file_path')
        if gltf_path:
            possible_paths.append(gltf_path.replace('.gltf', '_web.json').replace('.glb', '_web.json'))
        
        # Normalize paths for cross-platform compatibility
        possible_paths = [path.replace('\\', '/') if path else None for path in possible_paths]
        possible_paths = [path for path in possible_paths if path]  # Remove None values
        
        print(f"DEBUG: Checking possible paths: {possible_paths}")
        for path in possible_paths:
            print(f"DEBUG: Checking path: {path}")
            if os.path.exists(path):
                print(f"DEBUG: Path exists: {path}")
                try:
                    with open(path, 'r', encoding='utf-8') as f:
                        web_model_data = json.load(f)
                    web_model_path = path
                    print(f"DEBUG: Successfully loaded web model from: {path}")
                    
                    # Check what we loaded
                    if 'geometry' in web_model_data:
                        vertices_count = len(web_model_data['geometry'].get('vertices', []))
                        faces_count = len(web_model_data['geometry'].get('faces', []))
                        print(f"DEBUG: Loaded geometry - Vertices: {vertices_count}, Faces: {faces_count}")
                    
                    break
                except Exception as e:
                    print(f"Error loading web model from {path}: {e}")
                    continue
            else:
                print(f"DEBUG: Path does not exist: {path}")
        
        # If no web model found, create a basic one
        if not web_model_data:
            web_model_data = {
                'geometry': {
                    'vertices': [
                        -10, -5, 0,  10, -5, 0,  10, 5, 0,  -10, 5, 0,  # bottom
                        -10, -5, 10, 10, -5, 10, 10, 5, 10, -10, 5, 10  # top
                    ],
                    'faces': [
                        0, 1, 2, 0, 2, 3,  # bottom
                        4, 7, 6, 4, 6, 5,  # top
                        0, 4, 5, 0, 5, 1,  # front
                        2, 6, 7, 2, 7, 3,  # back
                        0, 3, 7, 0, 7, 4,  # left
                        1, 5, 6, 1, 6, 2   # right
                    ],
                    'materials': [
                        {'name': 'default', 'color': [0.8, 0.8, 0.8], 'opacity': 1.0}
                    ]
                },
                'viewer_config': {
                    'camera': {
                        'position': [0, 0, 20],
                        'target': [0, 0, 0],
                        'fov': 75
                    },
                    'lighting': {
                        'ambient': {'intensity': 0.4},
                        'directional': {'intensity': 0.8, 'position': [10, 10, 10]}
                    },
                    'controls': {
                        'enable_rotation': True,
                        'enable_zoom': True,
                        'enable_pan': True
                    }
                },
                'rooms': [
                    {'id': 'room_1', 'name': 'Living Room', 'area': 25.0, 'floor': 1},
                    {'id': 'room_2', 'name': 'Kitchen', 'area': 15.0, 'floor': 1}
                ]
            }
        
        # Transform to expected format
        print(f"DEBUG: model data: {model}")
        model_id = model.get('model_id')
        print(f"DEBUG: model_id: {model_id}")
        if not model_id:
            raise HTTPException(status_code=404, detail="Model ID not found")
            
        # Add IFC file path for the BIM viewer
        ifc_file_path = '/converted_models/1132_professional.ifc'  # Use the most complete IFC file
        
        transformed_model = {
            'model_id': model_id,
            'complex_id': model_id.replace('complex_', '') if model_id.startswith('complex_') else model_id,
            'model_name': model.get('model_name'),
            'building_name': model.get('building_name'),
            'status': 'web_ready',
            'last_updated': model.get('updated_at').isoformat() if model.get('updated_at') else None,
            'coordinates': {'lat': 52.33536958523035, 'lng': 5.235641209761205},  # Default coordinates
            'metadata': model.get('metadata', {}),
            'web_model': web_model_data,
            'web_model_path': web_model_path,
            'ifc_file_path': ifc_file_path,
            'conversion_status': 'web_ready'
        }
        
        # Return the model data directly at the top level for compatibility with the BIM viewer
        return transformed_model
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving BIM model: {str(e)}")

@router.get("/bim/models/{model_id}/rooms")
async def get_bim_model_rooms_compat(model_id: str, current_user: User = Depends(get_current_active_user)):
    """Compatibility endpoint for bim_viewer_standalone.html - Get rooms for a BIM model"""
    try:
        # Get the model data first
        model_response = await get_bim_model_compat(model_id, current_user)
        if not model_response.get('success'):
            raise HTTPException(status_code=404, detail="BIM model not found")
        
        model = model_response['model']
        rooms = model.get('web_model', {}).get('rooms', [])
        
        return {
            'success': True,
            'rooms': rooms
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving rooms: {str(e)}")

@router.get("/bim/viewer")
async def serve_bim_viewer_compat():
    """Compatibility endpoint for bim_viewer_standalone.html - Serve the 3D viewer"""
    try:
        # Return a simple HTML page that redirects to the standalone viewer
        html_content = """
        <!DOCTYPE html>
        <html>
        <head>
            <title>BIM Viewer</title>
            <meta http-equiv="refresh" content="0; url=/bim_viewer_standalone.html">
        </head>
        <body>
            <p>Redirecting to BIM Viewer...</p>
            <script>window.location.href = '/bim_viewer_standalone.html';</script>
        </body>
        </html>
        """
        return HTMLResponse(content=html_content)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error serving viewer: {str(e)}")

# Original endpoints
@router.get("/bim/models", response_model=List[BIMModelInfo])
async def get_bim_models(current_user: User = Depends(get_current_active_user)):
    """Get all available BIM models"""
    try:
        models = bim_integration.get_all_bim_models()
        return models
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving BIM models: {str(e)}")

@router.get("/bim/models/{model_id}")
async def get_bim_model_details(model_id: str, current_user: User = Depends(get_current_active_user)):
    """Get detailed information about a specific BIM model"""
    try:
        models = bim_integration.get_all_bim_models()
        model = next((m for m in models if m['model_id'] == model_id), None)
        
        if not model:
            raise HTTPException(status_code=404, detail="BIM model not found")
        
        return model
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving BIM model: {str(e)}")

@router.get("/bim/vhe/{vhe_id}/bim", response_model=Optional[VHEBIMData])
async def get_vhe_bim_data(vhe_id: str, current_user: User = Depends(get_current_active_user)):
    """Get BIM data for a specific VHE ID"""
    try:
        bim_data = bim_integration.get_bim_data_for_vhe(vhe_id)
        if not bim_data:
            raise HTTPException(status_code=404, detail="BIM data not found for this VHE ID")
        return bim_data
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving BIM data: {str(e)}")

@router.get("/bim/vhe/{vhe_id}/documents", response_model=List[DocumentInfo])
async def get_vhe_documents(vhe_id: str, current_user: User = Depends(get_current_active_user)):
    """Get all documents associated with a VHE ID"""
    try:
        documents = bim_integration.get_documents_for_vhe(vhe_id)
        return documents
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving documents: {str(e)}")

@router.post("/bim/vhe/{vhe_id}/documents")
async def upload_vhe_document(
    vhe_id: str,
    document_type: str,
    description: Optional[str] = None,
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_active_user)
):
    """Upload a document for a specific VHE ID"""
    try:
        # Create upload directory if it doesn't exist
        upload_dir = f"uploads/documents/{vhe_id}"
        os.makedirs(upload_dir, exist_ok=True)
        
        # Save the uploaded file
        file_path = os.path.join(upload_dir, file.filename)
        with open(file_path, "wb") as buffer:
            content = await file.read()
            buffer.write(content)
        
        # Register the document in the database
        success = bim_integration.upload_document(
            vhe_id=vhe_id,
            file_path=file_path,
            document_type=document_type,
            description=description
        )
        
        if not success:
            raise HTTPException(status_code=500, detail="Failed to register document")
        
        return {"message": "Document uploaded successfully", "file_path": file_path}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error uploading document: {str(e)}")

@router.get("/bim/documents/{document_id}/download")
async def download_document(document_id: int, current_user: User = Depends(get_current_active_user)):
    """Download a specific document"""
    try:
        # Get document info from database
        # This would require adding a method to get document by ID
        # For now, we'll return a placeholder
        raise HTTPException(status_code=501, detail="Document download not yet implemented")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error downloading document: {str(e)}")

@router.post("/bim/search/rooms")
async def search_rooms(request: RoomSearchRequest, current_user: User = Depends(get_current_active_user)):
    """Search for rooms based on various criteria"""
    try:
        vhe_with_bim = bim_integration.get_vhe_with_bim_data()
        
        # Apply filters
        results = vhe_with_bim
        
        if request.vhe_id:
            results = [r for r in results if request.vhe_id.lower() in r['vhe_id'].lower()]
        
        if request.room_type:
            results = [r for r in results if request.room_type.lower() in r.get('room_type', '').lower()]
        
        if request.floor_level is not None:
            results = [r for r in results if r.get('floor_level') == request.floor_level]
        
        if request.building_model:
            results = [r for r in results if request.building_model.lower() in r.get('bim_model_id', '').lower()]
        
        return {
            "total_results": len(results),
            "rooms": results
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error searching rooms: {str(e)}")

@router.post("/models/register")
async def register_bim_model(
    model_data: Dict[str, Any],
    current_user: User = Depends(get_current_active_user)
):
    """Register a new BIM model in the system"""
    try:
        success = bim_integration.register_bim_model(model_data)
        if not success:
            raise HTTPException(status_code=500, detail="Failed to register BIM model")
        
        return {"message": "BIM model registered successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error registering BIM model: {str(e)}")

@router.post("/bim/vhe/{vhe_id}/link-bim")
async def link_vhe_to_bim(
    vhe_id: str,
    room_data: Dict[str, Any],
    current_user: User = Depends(get_current_active_user)
):
    """Link a VHE record to BIM room data"""
    try:
        success = bim_integration.link_vhe_to_bim(vhe_id, room_data)
        if not success:
            raise HTTPException(status_code=500, detail="Failed to link VHE to BIM")
        
        return {"message": "VHE linked to BIM successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error linking VHE to BIM: {str(e)}")

@router.post("/bim/upload-ifc")
async def upload_ifc_model(
    file: UploadFile = File(...),
    model_name: Optional[str] = None,
    building_name: Optional[str] = None,
    description: Optional[str] = None,
    current_user: User = Depends(get_current_active_user)
):
    """Upload and process IFC file directly"""
    try:
        # Validate file type
        if not file.filename.lower().endswith('.ifc'):
            raise HTTPException(status_code=400, detail="Only IFC files are supported")
        
        # Create upload directory
        upload_dir = "uploads/ifc"
        os.makedirs(upload_dir, exist_ok=True)
        
        # Save the uploaded file
        file_path = os.path.join(upload_dir, file.filename)
        with open(file_path, "wb") as buffer:
            content = await file.read()
            buffer.write(content)
        
        # Process the IFC file
        result = ifc_upload_processor.process_ifc_upload(
            uploaded_file_path=file_path,
            model_name=model_name,
            building_name=building_name,
            description=description
        )
        
        if not result.get("success"):
            raise HTTPException(status_code=500, detail=f"Failed to process IFC file: {result.get('error')}")
        
        return {
            "message": "IFC file uploaded and processed successfully",
            "model_id": result["model_id"],
            "model_name": result["model_name"],
            "building_name": result["building_name"],
            "total_elements": result["total_elements"],
            "total_floors": result["total_floors"],
            "web_model_path": result["web_model_path"],
            "processed_date": result["processed_date"]
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error uploading IFC file: {str(e)}")

@router.get("/bim/uploaded-models")
async def get_uploaded_models(current_user: User = Depends(get_current_active_user)):
    """Get all uploaded IFC models"""
    try:
        models = bim_integration.get_all_bim_models()
        
        # Filter for uploaded models
        uploaded_models = [m for m in models if m.get('model_id', '').startswith('uploaded_')]
        
        return {
            "success": True,
            "models": uploaded_models,
            "count": len(uploaded_models)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving uploaded models: {str(e)}")
        
        return {"message": "VHE linked to BIM successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error linking VHE to BIM: {str(e)}")

@router.get("/statistics")
async def get_bim_statistics(current_user: User = Depends(get_current_active_user)):
    """Get BIM system statistics"""
    try:
        models = bim_integration.get_all_bim_models()
        vhe_with_bim = bim_integration.get_vhe_with_bim_data()
        
        # Calculate statistics
        total_models = len(models)
        total_rooms = len(vhe_with_bim)
        total_documents = sum(r.get('document_count', 0) for r in vhe_with_bim)
        
        # Room type distribution
        room_types = {}
        for room in vhe_with_bim:
            room_type = room.get('room_type', 'Unknown')
            room_types[room_type] = room_types.get(room_type, 0) + 1
        
        # Floor distribution
        floor_distribution = {}
        for room in vhe_with_bim:
            floor = room.get('floor_level', 0)
            floor_distribution[floor] = floor_distribution.get(floor, 0) + 1
        
        return {
            "total_models": total_models,
            "total_rooms": total_rooms,
            "total_documents": total_documents,
            "room_types": room_types,
            "floor_distribution": floor_distribution,
            "last_updated": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving statistics: {str(e)}")

@router.get("/health")
async def bim_health_check(current_user: User = Depends(get_current_active_user)):
    """Health check for BIM system"""
    try:
        # Test database connection
        models = bim_integration.get_all_bim_models()
        vhe_with_bim = bim_integration.get_vhe_with_bim_data()
        
        # Get registered Revit models
        revit_models = bim_processor.get_all_registered_models()
        
        return {
            "status": "healthy",
            "database_connected": True,
            "models_count": len(models),
            "rooms_count": len(vhe_with_bim),
            "revit_models_count": len(revit_models),
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        return {
            "status": "unhealthy",
            "database_connected": False,
            "error": str(e),
            "timestamp": datetime.now().isoformat()
        }

@router.get("/models/revit")
async def get_revit_models(current_user: User = Depends(get_current_active_user)):
    """Get all registered Revit models"""
    try:
        models = bim_processor.get_all_registered_models()
        return models
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving Revit models: {str(e)}")

@router.get("/pand/{pand_id}/bim")
async def get_pand_bim_model(pand_id: str, current_user: User = Depends(get_current_active_user)):
    """Get BIM model for a specific PAND ID"""
    try:
        model = bim_processor.get_model_by_pand(pand_id)
        if not model:
            raise HTTPException(status_code=404, detail="BIM model not found for this PAND ID")
        return model
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving PAND BIM model: {str(e)}")

@router.get("/vhe/{vhe_id}/bim")
async def get_vhe_bim_model(vhe_id: str, current_user: User = Depends(get_current_active_user)):
    """Get BIM model for a specific VHE ID"""
    try:
        model = bim_processor.get_model_by_vhe(vhe_id)
        if not model:
            raise HTTPException(status_code=404, detail="BIM model not found for this VHE ID")
        return model
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving VHE BIM model: {str(e)}")

@router.get("/complex/{complex_id}/bim")
async def get_complex_bim_model(complex_id: str, current_user: User = Depends(get_current_active_user)):
    """Get BIM model for a specific complex ID"""
    try:
        model = bim_processor.get_model_by_complex(complex_id)
        if not model:
            raise HTTPException(status_code=404, detail="BIM model not found for this complex ID")
        return model
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving complex BIM model: {str(e)}")

@router.get("/location/{lat}/{lon}/nearby")
async def get_nearby_bim_models(
    lat: float, 
    lon: float, 
    radius_m: float = 100,
    current_user: User = Depends(get_current_active_user)
):
    """Get BIM models within a radius of a location"""
    try:
        models = bim_processor.get_models_for_location(lat, lon, radius_m)
        return {
            "location": {"latitude": lat, "longitude": lon},
            "radius_m": radius_m,
            "models": models,
            "count": len(models)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving nearby BIM models: {str(e)}")

# Export the router
bim_router = router
