# GIS Portal - API Reference

## Overview
This document provides comprehensive API reference for the GIS Portal system. All endpoints require JWT authentication unless specified otherwise.

## Base URL
- **Development**: `http://localhost:8000`
- **Production**: `https://your-domain.com`

## Authentication
All authenticated endpoints require a valid JWT token in the Authorization header:
```
Authorization: Bearer <your-jwt-token>
```

---

## Authentication Endpoints

### POST /login
Authenticate user and receive JWT token.

**Request Body:**
```json
{
  "username": "admin",
  "password": "admin123"
}
```

**Response:**
```json
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
  "token_type": "bearer"
}
```

**Status Codes:**
- `200`: Authentication successful
- `401`: Invalid credentials

---

### GET /me
Get current user information.

**Headers:**
```
Authorization: Bearer <jwt-token>
```

**Response:**
```json
{
  "username": "admin",
  "email": "admin@example.com",
  "full_name": "Administrator",
  "role": "ADMIN",
  "is_active": true
}
```

**Status Codes:**
- `200`: User information retrieved
- `401`: Not authenticated

---

## Search Endpoints

### POST /real-search
Smart search router with NLP-powered query analysis.

**Headers:**
```
Authorization: Bearer <jwt-token>
Content-Type: application/json
```

**Request Body:**
```json
{
  "query": "jaagmeent 106",
  "radius_m": 1000
}
```

**Response:**
```json
{
  "type": "FeatureCollection",
  "features": [
    {
      "type": "Feature",
      "geometry": {
        "type": "Point",
        "coordinates": [5.2143, 52.3508]
      },
      "properties": {
        "vbo_id": "VBO123456",
        "address": "Jaagmeent 106",
        "postal_code": "1358 AL",
        "city": "Almere",
        "building_type": "residential",
        "construction_year": 2000,
        "energy_label": "A",
        "floor_area_m2": 120.5,
        "num_floors": 3
      }
    }
  ],
  "search_type": "exact_address",
  "parsed": {
    "street": "Jaagmeent",
    "number": "106",
    "city": "Almere",
    "confidence": 0.95
  }
}
```

**Search Types:**
- `exact_address`: Street name + number
- `directional`: Directional queries
- `street_name`: Street name only
- `postal_code`: Postal code search
- `neighborhood`: Neighborhood queries
- `building_type`: Building type search
- `id_search`: ID-based search
- `general`: General queries

---

### POST /api/real-search
Alias for `/real-search` endpoint.

---

### POST /search
Legacy search endpoint (deprecated, redirects to smart search).

**Headers:**
```
Authorization: Bearer <jwt-token>
Content-Type: application/json
```

**Request Body:**
```json
{
  "query": "almere building"
}
```

**Response:** Same as `/real-search`

---

### POST /api/search
Alias for `/search` endpoint.

---

## Data Endpoints

### GET /pand-gebieden
Get PAND (flood areas) data with optional filtering.

**Headers:**
```
Authorization: Bearer <jwt-token>
```

**Query Parameters:**
- `flood_risk_level` (optional): Filter by risk level
- `pand_type` (optional): Filter by PAND type
- `evacuation_zone` (optional): Filter by evacuation zone

**Example Request:**
```
GET /pand-gebieden?flood_risk_level=high&evacuation_zone=true
```

**Response:**
```json
{
  "type": "FeatureCollection",
  "features": [
    {
      "type": "Feature",
      "geometry": {
        "type": "Polygon",
        "coordinates": [[[5.2143, 52.3508], [5.2144, 52.3508], [5.2144, 52.3509], [5.2143, 52.3509], [5.2143, 52.3508]]]
      },
      "properties": {
        "id": 1,
        "pand_id": "PAND123",
        "pand_type": "residential",
        "flood_risk_level": "high",
        "water_level_m": 2.5,
        "evacuation_zone": true,
        "flood_protection_measures": "Dikes and pumps",
        "last_assessment_date": "2024-01-15"
      }
    }
  ]
}
```

---

### GET /api/pand-gebieden
Alias for `/pand-gebieden` endpoint.

---

### GET /vbo-objects
Get VBO (residential objects) data with optional filtering.

**Headers:**
```
Authorization: Bearer <jwt-token>
```

**Query Parameters:**
- `postal_code` (optional): Filter by postal code
- `building_type` (optional): Filter by building type
- `energy_label` (optional): Filter by energy label
- `property_type` (optional): Filter by property type
- `occupancy_status` (optional): Filter by occupancy status

**Example Request:**
```
GET /vbo-objects?postal_code=1358&energy_label=A
```

**Response:**
```json
{
  "type": "FeatureCollection",
  "features": [
    {
      "type": "Feature",
      "geometry": {
        "type": "Point",
        "coordinates": [5.2143, 52.3508]
      },
      "properties": {
        "id": 1,
        "vbo_id": "VBO123456",
        "pand_id": "PAND123",
        "address": "Jaagmeent 106",
        "postal_code": "1358 AL",
        "city": "Almere",
        "building_type": "residential",
        "construction_year": 2000,
        "floor_area_m2": 120.5,
        "num_floors": 3,
        "energy_label": "A",
        "occupancy_status": "occupied",
        "property_type": "apartment"
      }
    }
  ]
}
```

---

### GET /api/vbo-objects
Alias for `/vbo-objects` endpoint.

---

### GET /real-pand-data
Get real PAND data from Almere dataset.

**Headers:**
```
Authorization: Bearer <jwt-token>
```

**Response:** Same format as `/pand-gebieden` but with real data.

---

### GET /api/real-pand-data
Alias for `/real-pand-data` endpoint.

---

### GET /real-vhe-data
Get real VHE data from Almere dataset.

**Headers:**
```
Authorization: Bearer <jwt-token>
```

**Response:** Same format as `/vbo-objects` but with real data.

---

### GET /api/real-vhe-data
Alias for `/real-vhe-data` endpoint.

---

## Building Management Endpoints

### GET /buildings
Get building data with optional filtering.

**Headers:**
```
Authorization: Bearer <jwt-token>
```

**Query Parameters:**
- `energy_label` (optional): Filter by energy label
- `building_type` (optional): Filter by building type
- `construction_year_min` (optional): Minimum construction year
- `construction_year_max` (optional): Maximum construction year

**Response:**
```json
{
  "type": "FeatureCollection",
  "features": [
    {
      "type": "Feature",
      "geometry": {
        "type": "Point",
        "coordinates": [5.2143, 52.3508]
      },
      "properties": {
        "id": 1,
        "name": "Office Building Alpha",
        "address": "Business Street 123",
        "building_type": "office",
        "energy_label": "A+",
        "construction_year": 2015,
        "floor_area_m2": 2500.0
      }
    }
  ]
}
```

---

### GET /maintenance
Get maintenance records (requires INSPECTOR role).

**Headers:**
```
Authorization: Bearer <jwt-token>
```

**Query Parameters:**
- `status` (optional): Filter by status
- `priority` (optional): Filter by priority
- `maintenance_type` (optional): Filter by maintenance type

**Response:**
```json
{
  "type": "FeatureCollection",
  "features": [
    {
      "type": "Feature",
      "geometry": {
        "type": "Point",
        "coordinates": [5.2143, 52.3508]
      },
      "properties": {
        "id": 1,
        "maintenance_type": "roof_repair",
        "description": "Fix leaking roof",
        "priority": "high",
        "status": "pending",
        "estimated_cost": 5000.0,
        "scheduled_date": "2024-02-01",
        "assigned_to": "John Doe",
        "building_name": "Office Building Alpha",
        "address": "Business Street 123"
      }
    }
  ]
}
```

---

## Infrastructure Endpoints

### GET /infrastructure
Get infrastructure asset data.

**Headers:**
```
Authorization: Bearer <jwt-token>
```

**Response:**
```json
{
  "type": "FeatureCollection",
  "features": [
    {
      "type": "Feature",
      "geometry": {
        "type": "Point",
        "coordinates": [5.2143, 52.3508]
      },
      "properties": {
        "id": 1,
        "name": "Water Pump Station A",
        "asset_type": "water_infrastructure",
        "condition_rating": "good",
        "installation_date": "2010-05-15",
        "last_inspection_date": "2024-01-10",
        "next_inspection_date": "2024-07-10",
        "properties": {
          "capacity": "1000 L/min",
          "power_consumption": "75 kW"
        }
      }
    }
  ]
}
```

---

## Analysis Endpoints

### GET /flood-risk-analysis
Get flood risk analysis data (requires ANALYST role).

**Headers:**
```
Authorization: Bearer <jwt-token>
```

**Response:**
```json
{
  "flood_risk_analysis": [
    {
      "pand_id": "PAND123",
      "pand_type": "residential",
      "flood_risk_level": "high",
      "water_level_m": 2.5,
      "evacuation_zone": true,
      "num_buildings": 45,
      "avg_building_size": 150.2,
      "energy_efficient_buildings": 23,
      "occupied_buildings": 42
    }
  ]
}
```

---

### GET /building-statistics
Get building statistics by postal code.

**Headers:**
```
Authorization: Bearer <jwt-token>
```

**Response:**
```json
{
  "building_statistics": [
    {
      "postal_code": "1358",
      "total_buildings": 1250,
      "avg_floor_area": 145.8,
      "avg_construction_year": 1995,
      "energy_efficient_count": 450,
      "occupied_count": 1180,
      "residential_count": 1100,
      "commercial_count": 150
    }
  ]
}
```

---

### GET /stats
Get comprehensive system statistics (requires ANALYST role).

**Headers:**
```
Authorization: Bearer <jwt-token>
```

**Response:**
```json
{
  "buildings": {
    "total": 1250,
    "energy_efficient": 450,
    "avg_floor_area": 145.8
  },
  "maintenance": {
    "total": 89,
    "pending": 45,
    "in_progress": 23,
    "total_estimated_cost": 125000.0
  },
  "pand_gebieden": {
    "total": 67,
    "high_risk_areas": 12,
    "evacuation_zones": 8
  },
  "vbo_objects": {
    "total": 2100,
    "energy_efficient": 780,
    "occupied": 1950
  }
}
```

---

## Utility Endpoints

### GET /health
Health check endpoint (no authentication required).

**Response:**
```json
{
  "status": "healthy",
  "message": "GIS Portal API is running"
}
```

---

### GET /parse-query/{query}
Parse a query using NLP (requires authentication).

**Headers:**
```
Authorization: Bearer <jwt-token>
```

**Response:**
```json
{
  "query": "jaagmeent 106",
  "parsed": {
    "street": "Jaagmeent",
    "number": "106",
    "city": "Almere",
    "confidence": 0.95,
    "search_type": "exact_address"
  },
  "timestamp": "2024-01-15T10:30:00Z"
}
```

---

## Error Responses

### Authentication Error
```json
{
  "detail": "Not authenticated"
}
```

### Authorization Error
```json
{
  "detail": "Insufficient permissions"
}
```

### Validation Error
```json
{
  "detail": [
    {
      "loc": ["body", "query"],
      "msg": "field required",
      "type": "value_error.missing"
    }
  ]
}
```

### Server Error
```json
{
  "detail": "Internal server error"
}
```

---

## Rate Limiting
Currently, no rate limiting is implemented. Consider implementing rate limiting for production use.

## Caching
- Redis is used for caching search results and parsed queries
- Cache TTL: 1 hour for search results, 24 hours for parsed queries
- Cache keys are based on query content and user context

## Pagination
Currently, no pagination is implemented. All results are returned in a single response. Consider implementing pagination for large datasets.

## Filtering
Most endpoints support optional query parameters for filtering data. Filters are applied at the database level for optimal performance.

## Sorting
Data is returned in the order it's stored in the database. Custom sorting can be implemented by adding `sort_by` and `sort_order` parameters.

---

## Testing the API

### Using curl
```bash
# 1. Login to get token
TOKEN=$(curl -s -X POST "http://localhost:8000/login" \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"admin123"}' | \
  jq -r '.access_token')

# 2. Use token for authenticated requests
curl -X GET "http://localhost:8000/me" \
  -H "Authorization: Bearer $TOKEN"

# 3. Search for data
curl -X POST "http://localhost:8000/real-search" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"query":"jaagmeent 106"}'
```

### Using Python requests
```python
import requests

# 1. Login
response = requests.post("http://localhost:8000/login", json={
    "username": "admin",
    "password": "admin123"
})
token = response.json()["access_token"]

# 2. Set headers
headers = {"Authorization": f"Bearer {token}"}

# 3. Make authenticated requests
response = requests.get("http://localhost:8000/me", headers=headers)
print(response.json())

response = requests.post("http://localhost:8000/real-search", 
    headers=headers,
    json={"query": "jaagmeent 106"})
print(response.json())
```

---

## API Versioning
Currently, no API versioning is implemented. All endpoints are v1. Consider implementing versioning for future updates.

## Deprecation Policy
- Deprecated endpoints will be marked with a deprecation notice
- Deprecated endpoints will be supported for at least 6 months
- Migration guides will be provided for deprecated functionality

## Support
For API support and questions:
- Check the troubleshooting section in the main documentation
- Review container logs for debugging
- Use the provided test scripts to verify functionality
