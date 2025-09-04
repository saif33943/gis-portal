from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from typing import Any, Dict, Optional, List
import os
import json
import psycopg2
import re
from psycopg2.extras import RealDictCursor
from datetime import timedelta, datetime
from nlp import parse_query_spacy
from auth import (
    authenticate_user, create_access_token, get_current_active_user, 
    User, Token, UserRole, require_role
)
from cache import (
    get_cached_query_result, cache_query_result,
    get_cached_parsed_query, cache_parsed_query
)
from real_data_loader import real_data_loader
from enhanced_data_loader import enhanced_data_loader
from enhanced_search import EnhancedSearchEngine
from bim_api import bim_router
from bim_model_processor import bim_processor

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://gis:gis@localhost:5432/gis")
DEFAULT_RADIUS_M = int(os.getenv("SEARCH_DEFAULT_RADIUS_M", "10000"))

app = FastAPI(title="GIS Portal API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class SearchRequest(BaseModel):
    query: str
    radius_m: Optional[int] = None

class LoginRequest(BaseModel):
    username: str
    password: str

class BuildingFilter(BaseModel):
    energy_label: Optional[str] = None
    building_type: Optional[str] = None
    construction_year_min: Optional[int] = None
    construction_year_max: Optional[int] = None

class MaintenanceFilter(BaseModel):
    status: Optional[str] = None
    priority: Optional[str] = None
    maintenance_type: Optional[str] = None

class PandFilter(BaseModel):
    flood_risk_level: Optional[str] = None
    pand_type: Optional[str] = None
    evacuation_zone: Optional[bool] = None

class VboFilter(BaseModel):
    postal_code: Optional[str] = None
    building_type: Optional[str] = None
    energy_label: Optional[str] = None
    property_type: Optional[str] = None
    occupancy_status: Optional[str] = None

def get_db_conn():
    return psycopg2.connect(DATABASE_URL, cursor_factory=RealDictCursor)

@app.get("/health")
def health_check():
    return {"status": "healthy", "message": "GIS Portal API is running"}

@app.post("/login", response_model=Token)
async def login(login_data: LoginRequest):
    user = authenticate_user(login_data.username, login_data.password)
    if not user:
        raise HTTPException(
            status_code=401,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token_expires = timedelta(minutes=30)
    access_token = create_access_token(
        data={"sub": user["username"]}, expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}

@app.get("/me", response_model=User)
async def read_users_me(current_user: User = Depends(get_current_active_user)):
    return current_user

@app.get("/parse-query/{query}")
async def parse_query_endpoint(query: str, current_user: User = Depends(get_current_active_user)):
    """Parse a query using NLP and return the parsed result"""
    try:
        parsed = parse_query_spacy(query)
        return {
            "query": query,
            "parsed": parsed,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/search")
@app.post("/api/search")
async def search(req: SearchRequest, current_user: User = Depends(get_current_active_user)):
    """DEPRECATED: Redirect to smart search router for consistent results"""
    # Create a new request object and call the smart router logic directly
    try:
        query = req.query.strip()
        
        # Parse query with NLP for context
        parsed = parse_query_spacy(query)
        
        # Smart routing based on query analysis
        search_type = _identify_search_type(query, parsed)
        
        # Route to appropriate endpoint based on search type
        return _route_search_by_type(query, parsed, search_type)
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/buildings")
async def get_buildings(
    filter_params: BuildingFilter = Depends(),
    current_user: User = Depends(get_current_active_user)
):
    try:
        conn = get_db_conn()
        cursor = conn.cursor()
        
        sql = """
        SELECT 
            id, name, address, building_type, energy_label, 
            construction_year, floor_area_m2,
            ST_AsGeoJSON(geometry) as geometry
        FROM buildings
        WHERE 1=1
        """
        params = []
        
        if filter_params.energy_label:
            sql += " AND energy_label = %s"
            params.append(filter_params.energy_label)
        
        if filter_params.building_type:
            sql += " AND building_type = %s"
            params.append(filter_params.building_type)
        
        if filter_params.construction_year_min:
            sql += " AND construction_year >= %s"
            params.append(filter_params.construction_year_min)
        
        if filter_params.construction_year_max:
            sql += " AND construction_year <= %s"
            params.append(filter_params.construction_year_max)
        
        cursor.execute(sql, params)
        results = cursor.fetchall()
        cursor.close()
        conn.close()
        
        features = []
        for row in results:
            feature = {
                "type": "Feature",
                "geometry": json.loads(row["geometry"]),
                "properties": {
                    "id": row["id"],
                    "name": row["name"],
                    "address": row["address"],
                    "building_type": row["building_type"],
                    "energy_label": row["energy_label"],
                    "construction_year": row["construction_year"],
                    "floor_area_m2": float(row["floor_area_m2"]) if row["floor_area_m2"] else None
                }
            }
            features.append(feature)
        
        return {
            "type": "FeatureCollection",
            "features": features
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/maintenance")
async def get_maintenance(
    filter_params: MaintenanceFilter = Depends(),
    current_user: User = Depends(require_role(UserRole.INSPECTOR))
):
    try:
        conn = get_db_conn()
        cursor = conn.cursor()
        
        sql = """
        SELECT 
            mr.id, mr.maintenance_type, mr.description, mr.priority,
            mr.status, mr.estimated_cost, mr.scheduled_date,
            mr.completed_date, mr.assigned_to,
            b.name as building_name, b.address,
            ST_AsGeoJSON(b.geometry) as geometry
        FROM maintenance_records mr
        JOIN buildings b ON mr.building_id = b.id
        WHERE 1=1
        """
        params = []
        
        if filter_params.status:
            sql += " AND mr.status = %s"
            params.append(filter_params.status)
        
        if filter_params.priority:
            sql += " AND mr.priority = %s"
            params.append(filter_params.priority)
        
        if filter_params.maintenance_type:
            sql += " AND mr.maintenance_type = %s"
            params.append(filter_params.maintenance_type)
        
        cursor.execute(sql, params)
        results = cursor.fetchall()
        cursor.close()
        conn.close()
        
        features = []
        for row in results:
            feature = {
                "type": "Feature",
                "geometry": json.loads(row["geometry"]),
                "properties": {
                    "id": row["id"],
                    "maintenance_type": row["maintenance_type"],
                    "description": row["description"],
                    "priority": row["priority"],
                    "status": row["status"],
                    "estimated_cost": float(row["estimated_cost"]) if row["estimated_cost"] else None,
                    "scheduled_date": row["scheduled_date"].isoformat() if row["scheduled_date"] else None,
                    "completed_date": row["completed_date"].isoformat() if row["completed_date"] else None,
                    "assigned_to": row["assigned_to"],
                    "building_name": row["building_name"],
                    "address": row["address"]
                }
            }
            features.append(feature)
        
        return {
            "type": "FeatureCollection",
            "features": features
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/infrastructure")
async def get_infrastructure(current_user: User = Depends(get_current_active_user)):
    try:
        conn = get_db_conn()
        cursor = conn.cursor()
        
        sql = """
        SELECT 
            id, name, asset_type, condition_rating,
            installation_date, last_inspection_date, next_inspection_date,
            properties, ST_AsGeoJSON(geometry) as geometry
        FROM infrastructure
        """
        
        cursor.execute(sql)
        results = cursor.fetchall()
        cursor.close()
        conn.close()
        
        features = []
        for row in results:
            feature = {
                "type": "Feature",
                "geometry": json.loads(row["geometry"]),
                "properties": {
                    "id": row["id"],
                    "name": row["name"],
                    "asset_type": row["asset_type"],
                    "condition_rating": row["condition_rating"],
                    "installation_date": row["installation_date"].isoformat() if row["installation_date"] else None,
                    "last_inspection_date": row["last_inspection_date"].isoformat() if row["last_inspection_date"] else None,
                    "next_inspection_date": row["next_inspection_date"].isoformat() if row["next_inspection_date"] else None,
                    "properties": row["properties"]
                }
            }
            features.append(feature)
        
        return {
            "type": "FeatureCollection",
            "features": features
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/pand-gebieden")
@app.get("/api/pand-gebieden")
async def get_pand_gebieden(
    filter_params: PandFilter = Depends(),
    current_user: User = Depends(get_current_active_user)
):
    """Get PAND (flood areas) data"""
    try:
        conn = get_db_conn()
        cursor = conn.cursor()
        
        sql = """
        SELECT 
            id, pand_id, pand_type, flood_risk_level, water_level_m,
            evacuation_zone, flood_protection_measures, last_assessment_date,
            properties, ST_AsGeoJSON(geometry) as geometry
        FROM pand_gebieden
        WHERE 1=1
        """
        params = []
        
        if filter_params.flood_risk_level:
            sql += " AND flood_risk_level = %s"
            params.append(filter_params.flood_risk_level)
        
        if filter_params.pand_type:
            sql += " AND pand_type = %s"
            params.append(filter_params.pand_type)
        
        if filter_params.evacuation_zone is not None:
            sql += " AND evacuation_zone = %s"
            params.append(filter_params.evacuation_zone)
        
        cursor.execute(sql, params)
        results = cursor.fetchall()
        cursor.close()
        conn.close()
        
        features = []
        for row in results:
            feature = {
                "type": "Feature",
                "geometry": json.loads(row["geometry"]),
                "properties": {
                    "id": row["id"],
                    "pand_id": row["pand_id"],
                    "pand_type": row["pand_type"],
                    "flood_risk_level": row["flood_risk_level"],
                    "water_level_m": float(row["water_level_m"]) if row["water_level_m"] else None,
                    "evacuation_zone": row["evacuation_zone"],
                    "flood_protection_measures": row["flood_protection_measures"],
                    "last_assessment_date": row["last_assessment_date"].isoformat() if row["last_assessment_date"] else None,
                    "properties": row["properties"]
                }
            }
            features.append(feature)
        
        return {
            "type": "FeatureCollection",
            "features": features
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/vbo-objects")
@app.get("/api/vbo-objects")
async def get_vbo_objects(
    filter_params: VboFilter = Depends(),
    current_user: User = Depends(get_current_active_user)
):
    """Get VBO (residential objects) data"""
    try:
        conn = get_db_conn()
        cursor = conn.cursor()
        
        sql = """
        SELECT 
            id, vbo_id, pand_id, address, postal_code, city,
            building_type, construction_year, floor_area_m2, num_floors,
            energy_label, occupancy_status, property_type,
            ST_AsGeoJSON(geometry) as geometry
        FROM vbo_objects
        WHERE 1=1
        """
        params = []
        
        if filter_params.postal_code:
            sql += " AND postal_code = %s"
            params.append(filter_params.postal_code)
        
        if filter_params.building_type:
            sql += " AND building_type = %s"
            params.append(filter_params.building_type)
        
        if filter_params.energy_label:
            sql += " AND energy_label = %s"
            params.append(filter_params.energy_label)
        
        if filter_params.property_type:
            sql += " AND property_type = %s"
            params.append(filter_params.property_type)
        
        if filter_params.occupancy_status:
            sql += " AND occupancy_status = %s"
            params.append(filter_params.occupancy_status)
        
        cursor.execute(sql, params)
        results = cursor.fetchall()
        cursor.close()
        conn.close()
        
        features = []
        for row in results:
            feature = {
                "type": "Feature",
                "geometry": json.loads(row["geometry"]),
                "properties": {
                    "id": row["id"],
                    "vbo_id": row["vbo_id"],
                    "pand_id": row["pand_id"],
                    "address": row["address"],
                    "postal_code": row["postal_code"],
                    "city": row["city"],
                    "building_type": row["building_type"],
                    "construction_year": row["construction_year"],
                    "floor_area_m2": float(row["floor_area_m2"]) if row["floor_area_m2"] else None,
                    "num_floors": row["num_floors"],
                    "energy_label": row["energy_label"],
                    "occupancy_status": row["occupancy_status"],
                    "property_type": row["property_type"]
                }
            }
            features.append(feature)
        
        return {
            "type": "FeatureCollection",
            "features": features
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/flood-risk-analysis")
async def get_flood_risk_analysis(current_user: User = Depends(require_role(UserRole.ANALYST))):
    """Get flood risk analysis data"""
    try:
        conn = get_db_conn()
        cursor = conn.cursor()
        
        sql = """
        SELECT 
            pand_id, pand_type, flood_risk_level, water_level_m,
            evacuation_zone, num_buildings, avg_building_size,
            energy_efficient_buildings, occupied_buildings
        FROM flood_risk_analysis
        ORDER BY flood_risk_level DESC, num_buildings DESC
        """
        
        cursor.execute(sql)
        results = cursor.fetchall()
        cursor.close()
        conn.close()
        
        return {
            "flood_risk_analysis": [
                {
                    "pand_id": row["pand_id"],
                    "pand_type": row["pand_type"],
                    "flood_risk_level": row["flood_risk_level"],
                    "water_level_m": float(row["water_level_m"]) if row["water_level_m"] else None,
                    "evacuation_zone": row["evacuation_zone"],
                    "num_buildings": row["num_buildings"],
                    "avg_building_size": float(row["avg_building_size"]) if row["avg_building_size"] else None,
                    "energy_efficient_buildings": row["energy_efficient_buildings"],
                    "occupied_buildings": row["occupied_buildings"]
                }
                for row in results
            ]
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/building-statistics")
async def get_building_statistics(current_user: User = Depends(get_current_active_user)):
    """Get building statistics by postal code"""
    try:
        conn = get_db_conn()
        cursor = conn.cursor()
        
        sql = """
        SELECT 
            postal_code, total_buildings, avg_floor_area,
            avg_construction_year, energy_efficient_count,
            occupied_count, residential_count, commercial_count
        FROM building_statistics_by_postal_code
        ORDER BY postal_code
        """
        
        cursor.execute(sql)
        results = cursor.fetchall()
        cursor.close()
        conn.close()
        
        return {
            "building_statistics": [
                {
                    "postal_code": row["postal_code"],
                    "total_buildings": row["total_buildings"],
                    "avg_floor_area": float(row["avg_floor_area"]) if row["avg_floor_area"] else None,
                    "avg_construction_year": int(row["avg_construction_year"]) if row["avg_construction_year"] else None,
                    "energy_efficient_count": row["energy_efficient_count"],
                    "occupied_count": row["occupied_count"],
                    "residential_count": row["residential_count"],
                    "commercial_count": row["commercial_count"]
                }
                for row in results
            ]
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/stats")
async def get_stats(current_user: User = Depends(require_role(UserRole.ANALYST))):
    try:
        conn = get_db_conn()
        cursor = conn.cursor()
        
        # Building statistics
        cursor.execute("""
            SELECT 
                COUNT(*) as total_buildings,
                COUNT(CASE WHEN energy_label IN ('A+++', 'A++', 'A+', 'A') THEN 1 END) as energy_efficient,
                AVG(floor_area_m2) as avg_floor_area
            FROM buildings
        """)
        building_stats = cursor.fetchone()
        
        # Maintenance statistics
        cursor.execute("""
            SELECT 
                COUNT(*) as total_maintenance,
                COUNT(CASE WHEN status = 'pending' THEN 1 END) as pending,
                COUNT(CASE WHEN status = 'in_progress' THEN 1 END) as in_progress,
                SUM(estimated_cost) as total_estimated_cost
            FROM maintenance_records
        """)
        maintenance_stats = cursor.fetchone()
        
        # PAND statistics
        cursor.execute("""
            SELECT 
                COUNT(*) as total_pand_areas,
                COUNT(CASE WHEN flood_risk_level = 'high' THEN 1 END) as high_risk_areas,
                COUNT(CASE WHEN evacuation_zone = TRUE THEN 1 END) as evacuation_zones
            FROM pand_gebieden
        """)
        pand_stats = cursor.fetchone()
        
        # VBO statistics
        cursor.execute("""
            SELECT 
                COUNT(*) as total_vbo_objects,
                COUNT(CASE WHEN energy_label IN ('A+++', 'A++', 'A+', 'A') THEN 1 END) as energy_efficient_vbo,
                COUNT(CASE WHEN occupancy_status = 'occupied' THEN 1 END) as occupied_vbo
            FROM vbo_objects
        """)
        vbo_stats = cursor.fetchone()
        
        cursor.close()
        conn.close()
        
        return {
            "buildings": {
                "total": building_stats["total_buildings"],
                "energy_efficient": building_stats["energy_efficient"],
                "avg_floor_area": float(building_stats["avg_floor_area"]) if building_stats["avg_floor_area"] else 0
            },
            "maintenance": {
                "total": maintenance_stats["total_maintenance"],
                "pending": maintenance_stats["pending"],
                "in_progress": maintenance_stats["in_progress"],
                "total_estimated_cost": float(maintenance_stats["total_estimated_cost"]) if maintenance_stats["total_estimated_cost"] else 0
            },
            "pand_gebieden": {
                "total": pand_stats["total_pand_areas"],
                "high_risk_areas": pand_stats["high_risk_areas"],
                "evacuation_zones": pand_stats["evacuation_zones"]
            },
            "vbo_objects": {
                "total": vbo_stats["total_vbo_objects"],
                "energy_efficient": vbo_stats["energy_efficient_vbo"],
                "occupied": vbo_stats["occupied_vbo"]
            }
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Global enhanced search engine instance
enhanced_search_engine = None

# Real Data Endpoints
@app.on_event("startup")
async def startup_event():
    """Load real data on startup"""
    global enhanced_search_engine
    try:
        real_data_loader.load_all_data()
        print("✅ Real data loaded successfully on startup")
        
        # Initialize enhanced search engine
        enhanced_search_engine = EnhancedSearchEngine(real_data_loader)
        print("✅ Enhanced search engine initialized with proper filtering")
    except Exception as e:
        print(f"⚠️  Error loading real data: {e}")

@app.get("/real-pand-data")
@app.get("/api/real-pand-data")
async def get_real_pand_data(current_user: User = Depends(get_current_active_user)):
    """Get real PAND data from Almere"""
    try:
        return real_data_loader.get_pand_geojson()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/real-vhe-data")
@app.get("/api/real-vhe-data")
async def get_real_vhe_data(current_user: User = Depends(get_current_active_user)):
    """Get real VHE data from Almere"""
    try:
        return real_data_loader.get_vhe_geojson()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/real-data-stats")
async def get_real_data_stats(current_user: User = Depends(get_current_active_user)):
    """Get statistics about real data"""
    try:
        return real_data_loader.get_statistics()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/real-search")
@app.post("/api/real-search")
async def smart_search_router(req: SearchRequest, current_user: User = Depends(get_current_active_user)):
    """Smart search router that identifies search type and routes to appropriate endpoint"""
    try:
        query = req.query.strip()
        
        # Check cache first for non-exact address patterns
        if not re.match(r'^[A-Za-z]+\s+\d+', query, re.IGNORECASE):
            cached_result = get_cached_query_result(query)
            if cached_result:
                return cached_result
        
        # Parse query with NLP for context
        parsed = parse_query_spacy(query)
        
        # Smart routing based on query analysis
        search_type = _identify_search_type(query, parsed)
        
        # Route to appropriate endpoint based on search type
        if search_type == 'exact_address':
            # For exact addresses, use enhanced search for precise results
            if enhanced_search_engine:
                result = enhanced_search_engine.search(query, parsed)
                result["parsed"] = parsed
                result["search_type"] = "exact_address"
                return result
            else:
                # Fallback to address search
                result = real_data_loader.search_vhe_data(query)
                result["parsed"] = parsed
                result["search_type"] = "exact_address"
                return result
                
        elif search_type == 'directional':
            # Use direction search endpoint
            result = real_data_loader.search_by_direction(query)
            result["parsed"] = parsed
            result["search_type"] = "directional"
            return result
            
        elif search_type == 'street_name':
            # Use street search endpoint
            result = real_data_loader.search_by_street_name(query)
            result["parsed"] = parsed
            result["search_type"] = "street_name"
            return result
            
        elif search_type == 'postal_code':
            # Use postal code search endpoint
            result = real_data_loader.search_by_postal_code(query)
            result["parsed"] = parsed
            result["search_type"] = "postal_code"
            return result
            
        elif search_type == 'neighborhood':
            # Use neighborhood search endpoint
            result = real_data_loader.search_by_neighborhood(query)
            result["parsed"] = parsed
            result["search_type"] = "neighborhood"
            return result
            
        elif search_type == 'building_type':
            # Use PAND search for building types
            result = real_data_loader.search_pand_data(query)
            result["parsed"] = parsed
            result["search_type"] = "building_type"
            return result
            
        elif search_type == 'id_search':
            # Use enhanced search for ID searches
            if enhanced_search_engine:
                result = enhanced_search_engine.search(query, parsed)
                result["parsed"] = parsed
                result["search_type"] = "id_search"
                return result
            else:
                # Fallback to VHE search
                result = real_data_loader.search_vhe_data(query)
                result["parsed"] = parsed
                result["search_type"] = "id_search"
                return result
                
        else:
            # Default to enhanced search for general queries
            if enhanced_search_engine:
                result = enhanced_search_engine.search(query, parsed)
                result["parsed"] = parsed
                result["search_type"] = "general"
                return result
            else:
                # Fallback to VHE search
                result = real_data_loader.search_vhe_data(query)
                result["parsed"] = parsed
                result["search_type"] = "general"
                return result
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

def _route_search_by_type(query: str, parsed: Dict, search_type: str) -> Dict:
    """Route search to appropriate method based on search type"""
    print(f"🔍 DEBUG: _route_search_by_type called with search_type: {search_type}")
    
    if search_type == 'exact_address':
        print(f"🔍 DEBUG: Calling search_vhe_data for exact_address")
        result = real_data_loader.search_vhe_data(query)
        result["parsed"] = parsed
        result["search_type"] = "exact_address"
        return result
    elif search_type == 'directional':
        print(f"🔍 DEBUG: Calling search_by_direction for directional")
        result = real_data_loader.search_by_direction(query)
        result["parsed"] = parsed
        result["search_type"] = "directional"
        return result
    elif search_type == 'street_name':
        print(f"🔍 DEBUG: Calling search_by_street_name for street_name")
        result = real_data_loader.search_by_street_name(query)
        result["parsed"] = parsed
        result["search_type"] = "street_name"
        return result
    elif search_type == 'postal_code':
        print(f"🔍 DEBUG: Calling search_by_postal_code for postal_code")
        result = real_data_loader.search_by_postal_code(query)
        result["parsed"] = parsed
        result["search_type"] = "postal_code"
        return result
    elif search_type == 'neighborhood':
        print(f"🔍 DEBUG: Calling search_by_neighborhood for neighborhood")
        result = real_data_loader.search_by_neighborhood(query)
        result["parsed"] = parsed
        result["search_type"] = "neighborhood"
        return result
    elif search_type == 'id_search':
        print(f"🔍 DEBUG: Calling search_by_id for id_search")
        result = real_data_loader.search_by_id(query)
        print(f"🔍 DEBUG: search_by_id returned {len(result.get('features', []))} features")
        result["parsed"] = parsed
        result["search_type"] = "id_search"
        return result
    else:
        print(f"🔍 DEBUG: Calling search_vhe_data for general")
        result = real_data_loader.search_vhe_data(query)
        result["parsed"] = parsed
        result["search_type"] = "general"
        return result

def _identify_search_type(query: str, parsed: Dict) -> str:
    """Identify the most appropriate search type based on query analysis"""
    query_lower = query.lower().strip()
    
    # 1. Check for exact address pattern (street name + house number)
    # But exclude complex/neighborhood patterns and mixed patterns
    if (re.match(r'^[A-Za-z]+\s+\d+$', query, re.IGNORECASE) and 
        not any(keyword in query_lower for keyword in ['complex', 'bouwblok', 'wijk', 'buurt', 'neighborhood', 'gebouw', 'building', 'north', 'south', 'east', 'west', 'noord', 'zuid', 'oost', 'westen'])):
        return 'exact_address'
    
    # 2. Check for postal code pattern
    if re.match(r'^\d{4}\s*[A-Z]{2}$', query, re.IGNORECASE):
        return 'postal_code'
    
    # 3. Check for numeric ID pattern
    if re.match(r'^\d+$', query):
        return 'id_search'
    
    # 4. Check for building type keywords
    building_keywords = ['gebouw', 'building', 'buitenruimte', 'prive', 'private', 'pand']
    if any(keyword in query_lower for keyword in building_keywords):
        return 'building_type'
    
    # 5. Check for neighborhood/complex keywords
    neighborhood_keywords = ['complex', 'bouwblok', 'wijk', 'buurt', 'neighborhood']
    if any(keyword in query_lower for keyword in neighborhood_keywords):
        return 'neighborhood'
    
    # 6. Check for directional keywords
    direction_keywords = [
        'north', 'south', 'east', 'west', 'northeast', 'northwest', 'southeast', 'southwest',
        'noord', 'zuid', 'oost', 'westen', 'noordoost', 'noordwest', 'zuidoost', 'zuidwest',
        'n', 's', 'e', 'w', 'ne', 'nw', 'se', 'sw'
    ]
    # Check if query contains directional keywords
    if any(keyword in query_lower for keyword in direction_keywords):
        # Check if it's a pure directional query or has directional keywords as separate words
        if (query_lower in direction_keywords or 
            len(query_lower.split()) == 1 or
            any(keyword == word for word in query_lower.split() for keyword in direction_keywords)):
            # But exclude street names that might contain directional letters
            if not any(street_word in query_lower for street_word in ['meent', 'griend', 'straat', 'weg', 'laan']):
                return 'directional'
            # Special case: if it's a multi-word query with directional keywords, check if it's not an address pattern
            elif len(query_lower.split()) > 1:
                # If it contains directional keywords and is not an exact address pattern, it's directional
                if not re.match(r'^[A-Za-z]+\s+\d+$', query, re.IGNORECASE):
                    return 'directional'
    
    # 7. Check for street name indicators
    street_keywords = ['straat', 'street', 'weg', 'road', 'laan', 'lane', 'meent', 'griend']
    if any(keyword in query_lower for keyword in street_keywords):
        return 'street_name'
    
    # 8. Check if query contains only letters (likely street name)
    if re.match(r'^[A-Za-z\s]+$', query) and len(query.split()) <= 3:
        return 'street_name'
    
    # 9. Default to general search
    return 'general'

@app.post("/direction-search")
async def direction_search(req: SearchRequest, current_user: User = Depends(get_current_active_user)):
    """DEPRECATED: Redirect to smart search router for consistent results"""
    # Create a new request object and call the smart router logic directly
    try:
        query = req.query.strip()
        print(f"🔍 DEBUG: Direction search called with query: '{query}'")
        
        # Parse query with NLP for context
        parsed = parse_query_spacy(query)
        print(f"🔍 DEBUG: Parsed result: {parsed}")
        
        # Smart routing based on query analysis
        search_type = _identify_search_type(query, parsed)
        print(f"🔍 DEBUG: Identified search type: {search_type}")
        
        # Route to appropriate endpoint based on search type
        print(f"🔍 DEBUG: Using {search_type} search")
        return _route_search_by_type(query, parsed, search_type)
            
    except Exception as e:
        print(f"🔍 DEBUG: Error in direction search: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/address-search")
async def address_search(req: SearchRequest, current_user: User = Depends(get_current_active_user)):
    """DEPRECATED: Redirect to smart search router for consistent results"""
    # Create a new request object and call the smart router logic directly
    try:
        query = req.query.strip()
        
        # Parse query with NLP for context
        parsed = parse_query_spacy(query)
        
        # Smart routing based on query analysis
        search_type = _identify_search_type(query, parsed)
        
        # Route to appropriate endpoint based on search type
        return _route_search_by_type(query, parsed, search_type)
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/street-search")
async def street_search(req: SearchRequest, current_user: User = Depends(get_current_active_user)):
    """DEPRECATED: Redirect to smart search router for consistent results"""
    # Create a new request object and call the smart router logic directly
    try:
        query = req.query.strip()
        
        # Parse query with NLP for context
        parsed = parse_query_spacy(query)
        
        # Smart routing based on query analysis
        search_type = _identify_search_type(query, parsed)
        
        # Route to appropriate endpoint based on search type
        return _route_search_by_type(query, parsed, search_type)
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/postal-search")
async def postal_search(req: SearchRequest, current_user: User = Depends(get_current_active_user)):
    """DEPRECATED: Redirect to smart search router for consistent results"""
    # Create a new request object and call the smart router logic directly
    try:
        query = req.query.strip()
        
        # Parse query with NLP for context
        parsed = parse_query_spacy(query)
        
        # Smart routing based on query analysis
        search_type = _identify_search_type(query, parsed)
        
        # Route to appropriate endpoint based on search type
        return _route_search_by_type(query, parsed, search_type)
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/neighborhood-search")
async def neighborhood_search(req: SearchRequest, current_user: User = Depends(get_current_active_user)):
    """DEPRECATED: Redirect to smart search router for consistent results"""
    # Create a new request object and call the smart router logic directly
    try:
        query = req.query.strip()
        
        # Parse query with NLP for context
        parsed = parse_query_spacy(query)
        
        # Smart routing based on query analysis
        search_type = _identify_search_type(query, parsed)
        
        # Route to appropriate endpoint based on search type
        return _route_search_by_type(query, parsed, search_type)
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Enhanced Search Endpoints
@app.post("/search/complex")
async def search_complex(req: SearchRequest, current_user: User = Depends(get_current_active_user)):
    """Search by complex name"""
    try:
        if enhanced_search_engine:
            result = enhanced_search_engine.search_by_complex(req.query)
        else:
            result = real_data_loader.search_pand_data(req.query)
        result["query"] = req.query
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/search/bouwblok")
async def search_bouwblok(req: SearchRequest, current_user: User = Depends(get_current_active_user)):
    """Search by bouwblok name"""
    try:
        if enhanced_search_engine:
            result = enhanced_search_engine.search_by_bouwblok(req.query)
        else:
            result = real_data_loader.search_pand_data(req.query)
        result["query"] = req.query
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/search/pand")
async def search_pand(req: SearchRequest, current_user: User = Depends(get_current_active_user)):
    """Search by PAND-related criteria"""
    try:
        if enhanced_search_engine:
            result = enhanced_search_engine.search_by_pand(req.query)
        else:
            result = real_data_loader.search_pand_data(req.query)
        result["query"] = req.query
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/search/shp-cat")
async def search_shp_cat(req: SearchRequest, current_user: User = Depends(get_current_active_user)):
    """Search by SHP_Cat (building type)"""
    try:
        if enhanced_search_engine:
            result = enhanced_search_engine.search_by_shp_cat(req.query)
        else:
            result = real_data_loader.search_pand_data(req.query)
        result["query"] = req.query
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/search/vhe")
async def search_vhe(req: SearchRequest, current_user: User = Depends(get_current_active_user)):
    """Search by VHE-related criteria"""
    try:
        if enhanced_search_engine:
            result = enhanced_search_engine.search_by_vhe(req.query)
        else:
            result = real_data_loader.search_vhe_data(req.query)
        result["query"] = req.query
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/search/address")
async def search_address(req: SearchRequest, current_user: User = Depends(get_current_active_user)):
    """Search by address (street + number)"""
    try:
        if enhanced_search_engine:
            result = enhanced_search_engine.search_by_address(req.query)
        else:
            result = real_data_loader.search_vhe_data(req.query)
        result["query"] = req.query
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/search/street")
async def search_street(req: SearchRequest, current_user: User = Depends(get_current_active_user)):
    """Search by street name"""
    try:
        if enhanced_search_engine:
            result = enhanced_search_engine.search_by_street(req.query)
        else:
            result = real_data_loader.search_by_street_name(req.query)
        result["query"] = req.query
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/search/postal")
async def search_postal(req: SearchRequest, current_user: User = Depends(get_current_active_user)):
    """Search by postal code"""
    try:
        if enhanced_search_engine:
            result = enhanced_search_engine.search_by_postal_code(req.query)
        else:
            result = real_data_loader.search_by_postal_code(req.query)
        result["query"] = req.query
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/search/city")
async def search_city(req: SearchRequest, current_user: User = Depends(get_current_active_user)):
    """Search by city/woonplaats"""
    try:
        if enhanced_search_engine:
            result = enhanced_search_engine.search_by_city(req.query)
        else:
            result = real_data_loader.search_vhe_data(req.query)
        result["query"] = req.query
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/search/id")
async def search_id(req: SearchRequest, current_user: User = Depends(get_current_active_user)):
    """Search by ID (PAND_ID, VBO_ID, VHE_ID)"""
    try:
        if enhanced_search_engine:
            result = enhanced_search_engine.search_by_id(req.query)
        else:
            # Try both PAND and VHE data
            pand_result = real_data_loader.search_pand_data(req.query)
            vhe_result = real_data_loader.search_vhe_data(req.query)
            
            # Combine results
            combined_features = pand_result.get('features', []) + vhe_result.get('features', [])
            result = {
                "type": "FeatureCollection",
                "features": combined_features,
                "query": req.query
            }
        result["query"] = req.query
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/search-suggestions/{partial_query}")
async def get_search_suggestions(partial_query: str, current_user: User = Depends(get_current_active_user)):
    """Get search suggestions based on partial query"""
    try:
        if enhanced_search_engine:
            suggestions = enhanced_search_engine.get_search_suggestions(partial_query)
        else:
            suggestions = real_data_loader.get_search_suggestions(partial_query)
        
        return {
            "suggestions": suggestions,
            "query": partial_query,
            "count": len(suggestions)
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Enhanced Data Loader Initialization
@app.on_event("startup")
async def startup_event():
    """Initialize enhanced data loader on startup"""
    try:
        success = enhanced_data_loader.load_all_data()
        if success:
            print("✅ Enhanced data loader initialized successfully")
        else:
            print("❌ Failed to initialize enhanced data loader")
    except Exception as e:
        print(f"❌ Error initializing enhanced data loader: {e}")

# Enhanced GIS API Endpoints
@app.get("/api/enhanced/vhe-data")
async def get_enhanced_vhe_data(current_user: User = Depends(get_current_active_user)):
    """Get enhanced VHE data with 3D model information"""
    try:
        if not enhanced_data_loader.loaded:
            raise HTTPException(status_code=503, detail="Enhanced data loader not ready")
        
        geojson_data = enhanced_data_loader.get_geojson_for_vhes()
        return {
            "success": True,
            "data": geojson_data,
            "count": len(geojson_data["features"]),
            "3d_models_count": len(enhanced_data_loader.get_vhes_with_3d_models())
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/enhanced/pand-data")
async def get_enhanced_pand_data(current_user: User = Depends(get_current_active_user)):
    """Get enhanced PAND data with 3D model information"""
    try:
        if not enhanced_data_loader.loaded:
            raise HTTPException(status_code=503, detail="Enhanced data loader not ready")
        
        geojson_data = enhanced_data_loader.get_geojson_for_pands()
        return {
            "success": True,
            "data": geojson_data,
            "count": len(geojson_data["features"]),
            "3d_models_count": len([p for p in enhanced_data_loader.pand_buildings.values() if p.glb_data])
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/enhanced/3d-models")
async def get_3d_models_data(current_user: User = Depends(get_current_active_user)):
    """Get all 3D models data"""
    try:
        if not enhanced_data_loader.loaded:
            raise HTTPException(status_code=503, detail="Enhanced data loader not ready")
        
        models_data = enhanced_data_loader.get_3d_models_data()
        return {
            "success": True,
            "data": models_data,
            "total_vhe_models": len(models_data["vhe_models"]),
            "total_pand_models": len(models_data["pand_models"]),
            "total_bouwblok_models": len(models_data["bouwblok_models"]),
            "total_complex_models": len(models_data["complex_models"])
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/enhanced/vhe/{vhe_id}")
async def get_vhe_details(vhe_id: str, current_user: User = Depends(get_current_active_user)):
    """Get detailed information for a specific VHE unit"""
    try:
        if not enhanced_data_loader.loaded:
            raise HTTPException(status_code=503, detail="Enhanced data loader not ready")
        
        vhe = enhanced_data_loader.get_vhe_by_id(vhe_id)
        if not vhe:
            raise HTTPException(status_code=404, detail="VHE unit not found")
        
        # Get related data
        pand = enhanced_data_loader.get_pand_by_id(vhe.pand_id)
        bouwblok = enhanced_data_loader.get_bouwblok_by_id(vhe.bouwblok)
        complex_area = enhanced_data_loader.get_complex_by_id(vhe.complex)
        
        return {
            "success": True,
            "vhe": {
                "vhe_id": vhe.vhe_id,
                "vbo_id": vhe.vbo_id,
                "pand_id": vhe.pand_id,
                "bouwblok": vhe.bouwblok,
                "complex": vhe.complex,
                "address": vhe.address,
                "coordinates": vhe.coordinates,
                "has_3d_model": vhe.glb_data is not None,
                "glb_data": vhe.glb_data
            },
            "related": {
                "pand": {
                    "pand_id": pand.pand_id if pand else None,
                    "vbo_count": len(pand.vbo_ids) if pand else 0,
                    "coordinates": pand.coordinates if pand else None,
                    "has_3d_model": pand.glb_data is not None if pand else False
                },
                "bouwblok": {
                    "bouwblok_id": bouwblok.bouwblok_id if bouwblok else None,
                    "complex": bouwblok.complex if bouwblok else None,
                    "coordinates": bouwblok.coordinates if bouwblok else None,
                    "has_3d_model": bouwblok.glb_data is not None if bouwblok else False
                },
                "complex": {
                    "complex_id": complex_area.complex_id if complex_area else None,
                    "coordinates": complex_area.coordinates if complex_area else None,
                    "has_3d_model": complex_area.glb_data is not None if complex_area else False
                }
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/enhanced/pand/{pand_id}")
async def get_pand_details(pand_id: str, current_user: User = Depends(get_current_active_user)):
    """Get detailed information for a specific PAND building"""
    try:
        if not enhanced_data_loader.loaded:
            raise HTTPException(status_code=503, detail="Enhanced data loader not ready")
        
        pand = enhanced_data_loader.get_pand_by_id(pand_id)
        if not pand:
            raise HTTPException(status_code=404, detail="PAND building not found")
        
        # Get VHE units in this PAND
        vhes = enhanced_data_loader.get_vhes_by_pand(pand_id)
        
        return {
            "success": True,
            "pand": {
                "pand_id": pand.pand_id,
                "bouwblok": pand.bouwblok,
                "complex": pand.complex,
                "vbo_ids": pand.vbo_ids,
                "vbo_count": len(pand.vbo_ids),
                "coordinates": pand.coordinates,
                "has_3d_model": pand.glb_data is not None,
                "glb_data": pand.glb_data
            },
            "vhe_units": [
                {
                    "vhe_id": vhe.vhe_id,
                    "vbo_id": vhe.vbo_id,
                    "address": f"{vhe.address['straatnaam']} {vhe.address['huisnummer']}",
                    "coordinates": vhe.coordinates,
                    "has_3d_model": vhe.glb_data is not None
                }
                for vhe in vhes
            ],
            "vhe_count": len(vhes)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Include BIM router
app.include_router(bim_router)

# Mount static files for IFC and other model files
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")
app.mount("/sample_data", StaticFiles(directory="sample_data"), name="sample_data")
app.mount("/web_models", StaticFiles(directory="web_models"), name="web_models")
app.mount("/converted_models", StaticFiles(directory="converted_models"), name="converted_models")