# GIS Portal - Comprehensive Documentation

## Table of Contents
1. [System Overview](#system-overview)
2. [Architecture](#architecture)
3. [Data Flow](#data-flow)
4. [API Endpoints](#api-endpoints)
5. [Authentication & Security](#authentication--security)
6. [Database Schema](#database-schema)
7. [Frontend Components](#frontend-components)
8. [Deployment & Docker](#deployment--docker)
9. [Development Guide](#development-guide)
10. [Troubleshooting](#troubleshooting)

---

## System Overview

The GIS Portal is a comprehensive Geographic Information System designed for Dutch spatial data management. It provides advanced mapping capabilities, real-time data visualization, and intelligent search functionality for spatial data including buildings, flood areas (PAND), and residential objects (VBO).

### Key Features
- **Interactive Mapping**: Leaflet-based map interface with multiple data layers
- **Smart Search**: NLP-powered search with context-aware routing
- **Real-time Data**: Live data from Dutch spatial databases
- **3D BIM Integration**: Support for Building Information Modeling
- **Role-based Access Control**: Multi-level user permissions
- **Caching System**: Redis-based performance optimization
- **Mobile Responsive**: Optimized for various device sizes

---

## Architecture

### High-Level Architecture
```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Frontend      │    │   Nginx Proxy   │    │   FastAPI       │
│   (Port 3000)   │◄──►│   (Port 80)     │◄──►│   Backend      │
│                 │    │                 │    │   (Port 8000)   │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                                │                       │
                                ▼                       ▼
                       ┌─────────────────┐    ┌─────────────────┐
                       │   PostgreSQL    │    │     Redis       │
                       │   + PostGIS     │    │     Cache       │
                       │   (Port 5432)   │    │   (Port 6379)   │
                       └─────────────────┘    └─────────────────┘
```

### Service Architecture
```
┌─────────────────────────────────────────────────────────────────┐
│                        Docker Compose                          │
├─────────────────────────────────────────────────────────────────┤
│  Service    │ Container Name │ Port │ Description              │
├─────────────┼────────────────┼──────┼──────────────────────────┤
│  web        │ gis_web        │ 3000 │ Frontend + Nginx Proxy   │
│  server     │ gis_server     │ 8000 │ FastAPI Backend          │
│  postgis    │ gis_postgis    │ 5432 │ Spatial Database         │
│  redis      │ gis_redis      │ 6379 │ Caching Layer            │
│  pgadmin    │ gis_pgadmin    │ 5050 │ Database Admin Tool      │
└─────────────────────────────────────────────────────────────────┘
```

---

## Data Flow

### 1. User Authentication Flow
```
┌─────────────┐    ┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│   User      │───►│  Frontend   │───►│   Backend   │───►│ PostgreSQL  │
│  Login      │    │  (Port 3000)│    │  (Port 8000)│    │   (Port 5432)│
└─────────────┘    └─────────────┘    └─────────────┘    └─────────────┘
       │                   │                   │                   │
       │                   │                   │                   │
       ▼                   ▼                   ▼                   ▼
┌─────────────┐    ┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│  JWT Token  │◄───│  JWT Token  │◄───│  JWT Token  │◄───│ User Record │
│  Generated  │    │  Received   │    │  Generated  │    │  Retrieved  │
└─────────────┘    └─────────────┘    └─────────────┘    └─────────────┘
```

### 2. Search Data Flow
```
┌─────────────┐    ┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│   User      │───►│  Frontend   │───►│   Backend   │───►│   NLP       │
│  Query      │    │  Search     │    │  Search     │    │  Parser     │
│             │    │  Request    │    │  Router     │    │             │
└─────────────┘    └─────────────┘    └─────────────┘    └─────────────┘
       │                   │                   │                   │
       │                   │                   │                   │
       ▼                   ▼                   ▼                   ▼
┌─────────────┐    ┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│  Search     │◄───│  GeoJSON    │◄───│  Data       │◄───│  Parsed     │
│  Results    │    │  Response   │    │  Loader     │    │  Query      │
└─────────────┘    └─────────────┘    └─────────────┘    └─────────────┘
       │                   │                   │                   │
       │                   │                   │                   │
       ▼                   ▼                   ▼                   ▼
┌─────────────┐    ┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│  Map        │    │  Cache      │    │  Redis      │    │  Search     │
│  Display    │    │  Update     │    │  Storage    │    │  Type       │
└─────────────┘    └─────────────┘    └─────────────┘    └─────────────┘
```

### 3. Data Loading Flow
```
┌─────────────┐    ┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│  Frontend   │───►│   Backend   │───►│  Real Data  │───►│ PostgreSQL  │
│  Page Load  │    │  Data       │    │  Loader     │    │  + PostGIS  │
│             │    │  Endpoints  │    │             │    │             │
└─────────────┘    └─────────────┘    └─────────────┘    └─────────────┘
       │                   │                   │                   │
       │                   │                   │                   │
       ▼                   ▼                   ▼                   ▼
┌─────────────┐    ┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│  Map        │◄───│  GeoJSON    │◄───│  Spatial    │◄───│  Spatial    │
│  Layers     │    │  Data       │    │  Queries    │    │  Data       │
└─────────────┘    └─────────────┘    └─────────────┘    └─────────────┘
```

---

## API Endpoints

### Authentication Endpoints
| Method | Endpoint | Description | Authentication |
|--------|----------|-------------|----------------|
| `POST` | `/login` | User authentication | None |
| `GET` | `/me` | Get current user info | JWT Required |

### Search Endpoints
| Method | Endpoint | Description | Authentication |
|--------|----------|-------------|----------------|
| `POST` | `/real-search` | Smart search router | JWT Required |
| `POST` | `/api/real-search` | Smart search router (API) | JWT Required |
| `POST` | `/search` | Legacy search endpoint | JWT Required |
| `POST` | `/api/search` | Legacy search endpoint (API) | JWT Required |

### Data Endpoints
| Method | Endpoint | Description | Authentication |
|--------|----------|-------------|----------------|
| `GET` | `/pand-gebieden` | Get PAND (flood areas) data | JWT Required |
| `GET` | `/api/pand-gebieden` | Get PAND data (API) | JWT Required |
| `GET` | `/vbo-objects` | Get VBO (residential) data | JWT Required |
| `GET` | `/api/vbo-objects` | Get VBO data (API) | JWT Required |
| `GET` | `/real-pand-data` | Get real PAND data | JWT Required |
| `GET` | `/api/real-pand-data` | Get real PAND data (API) | JWT Required |
| `GET` | `/real-vhe-data` | Get real VHE data | JWT Required |
| `GET` | `/api/real-vhe-data` | Get real VHE data (API) | JWT Required |

### Utility Endpoints
| Method | Endpoint | Description | Authentication |
|--------|----------|-------------|----------------|
| `GET` | `/health` | Health check | None |
| `GET` | `/stats` | System statistics | JWT Required |
| `GET` | `/parse-query/{query}` | NLP query parsing | JWT Required |

---

## Authentication & Security

### JWT Token Structure
```json
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
  "token_type": "bearer"
}
```

### User Roles
- **ADMIN**: Full system access
- **INSPECTOR**: Maintenance and inspection data access
- **ANALYST**: Statistical and analytical data access
- **USER**: Basic data access

### Security Features
- JWT-based authentication with 30-minute expiration
- Role-based access control (RBAC)
- CORS middleware for cross-origin requests
- Input validation with Pydantic models
- SQL injection protection with parameterized queries

---

## Database Schema

### Core Tables

#### 1. Buildings Table
```sql
CREATE TABLE buildings (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255),
    address TEXT,
    building_type VARCHAR(100),
    energy_label VARCHAR(10),
    construction_year INTEGER,
    floor_area_m2 DECIMAL(10,2),
    geometry GEOMETRY(POINT, 4326)
);
```

#### 2. PAND Gebieden Table (Flood Areas)
```sql
CREATE TABLE pand_gebieden (
    id SERIAL PRIMARY KEY,
    pand_id VARCHAR(50),
    pand_type VARCHAR(100),
    flood_risk_level VARCHAR(20),
    water_level_m DECIMAL(8,3),
    evacuation_zone BOOLEAN,
    flood_protection_measures TEXT,
    last_assessment_date DATE,
    properties JSONB,
    geometry GEOMETRY(POLYGON, 4326)
);
```

#### 3. VBO Objects Table (Residential Objects)
```sql
CREATE TABLE vbo_objects (
    id SERIAL PRIMARY KEY,
    vbo_id VARCHAR(50),
    pand_id VARCHAR(50),
    address TEXT,
    postal_code VARCHAR(10),
    city VARCHAR(100),
    building_type VARCHAR(100),
    construction_year INTEGER,
    floor_area_m2 DECIMAL(10,2),
    num_floors INTEGER,
    energy_label VARCHAR(10),
    occupancy_status VARCHAR(50),
    property_type VARCHAR(100),
    geometry GEOMETRY(POINT, 4326)
);
```

#### 4. Maintenance Records Table
```sql
CREATE TABLE maintenance_records (
    id SERIAL PRIMARY KEY,
    building_id INTEGER REFERENCES buildings(id),
    maintenance_type VARCHAR(100),
    description TEXT,
    priority VARCHAR(20),
    status VARCHAR(20),
    estimated_cost DECIMAL(10,2),
    scheduled_date DATE,
    completed_date DATE,
    assigned_to VARCHAR(100)
);
```

---

## Frontend Components

### Main Components Structure
```
web/index.html
├── Header Component
│   ├── Brand/Logo
│   ├── Navigation Menu
│   └── User Authentication
├── Map Component
│   ├── Leaflet Map Container
│   ├── Layer Controls
│   └── Map Tools
├── Search Component
│   ├── Search Input
│   ├── Search Results
│   └── Search Filters
├── Data Panel Component
│   ├── Data Tables
│   ├── Statistics
│   └── Export Options
└── BIM Viewer Component
    ├── 3D Model Viewer
    ├── Model Controls
    └── Property Inspector
```

### Key JavaScript Functions

#### 1. Authentication Management
```javascript
async function authenticateUser(username, password) {
    const response = await fetch('/login', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ username, password })
    });
    return response.json();
}
```

#### 2. Search Functionality
```javascript
async function runSearch(query) {
    const response = await makeAuthenticatedRequest('/api/real-search', {
        method: 'POST',
        body: JSON.stringify({ query })
    });
    return response.json();
}
```

#### 3. Data Loading
```javascript
async function loadMapData() {
    const [pandResponse, vheResponse] = await Promise.all([
        makeAuthenticatedRequest('/api/real-pand-data'),
        makeAuthenticatedRequest('/api/real-vhe-data')
    ]);
    return { pand: pandResponse.json(), vhe: vheResponse.json() };
}
```

---

## Deployment & Docker

### Docker Compose Configuration
```yaml
version: '3.9'

services:
  postgis:
    image: postgis/postgis:15-3.4
    container_name: gis_postgis
    environment:
      POSTGRES_DB: gis
      POSTGRES_USER: gis
      POSTGRES_PASSWORD: gis
    ports:
      - "5432:5432"
    volumes:
      - ./db/init:/docker-entrypoint-initdb.d:ro

  redis:
    image: redis:7-alpine
    container_name: gis_redis
    ports:
      - "6379:6379"

  server:
    build: ./server
    container_name: gis_server
    environment:
      DATABASE_URL: postgresql://gis:gis@postgis:5432/gis
      REDIS_HOST: redis
      REDIS_PORT: 6379
    ports:
      - "8000:8000"
    depends_on:
      postgis:
        condition: service_healthy
      redis:
        condition: service_healthy

  web:
    build: ./web
    container_name: gis_web
    ports:
      - "3000:80"
    depends_on:
      - server
```

### Container Startup Order
1. **PostGIS**: Database initialization
2. **Redis**: Cache service startup
3. **Server**: Backend API startup
4. **Web**: Frontend and proxy startup

### Port Mappings
- **Frontend**: `http://localhost:3000`
- **Backend API**: `http://localhost:8000`
- **Database**: `localhost:5432`
- **Cache**: `localhost:6379`
- **Database Admin**: `http://localhost:5050`

---

## Development Guide

### Prerequisites
- Docker Desktop
- Python 3.8+
- PostgreSQL with PostGIS extension
- Redis server

### Local Development Setup
```bash
# 1. Clone the repository
git clone <repository-url>
cd gis-portal

# 2. Start all services
docker-compose up -d

# 3. Check service status
docker-compose ps

# 4. View logs
docker-compose logs -f server
docker-compose logs -f web

# 5. Access the application
# Frontend: http://localhost:3000
# Backend: http://localhost:8000
# API Docs: http://localhost:8000/docs
```

### Development Workflow
1. **Code Changes**: Modify files in `server/` or `web/` directories
2. **Container Restart**: Restart specific containers for changes to take effect
3. **Testing**: Use provided test scripts to verify functionality
4. **Debugging**: Check container logs for errors

### Testing
```bash
# Test search functionality
python test_web_interface.py

# Test API endpoints
python test_api_endpoint.py

# Test comprehensive functionality
python comprehensive_gis_portal_test.py
```

---

## Troubleshooting

### Common Issues

#### 1. Search Not Working
**Symptoms**: Search returns "No results found" for all queries
**Causes**: 
- Authentication token expired
- Backend service not running
- Database connection issues
- Nginx routing problems

**Solutions**:
```bash
# Check container status
docker-compose ps

# Restart services
docker-compose restart server web

# Check backend logs
docker-compose logs server

# Verify API endpoints
curl -X POST "http://localhost:8000/health"
```

#### 2. Database Connection Issues
**Symptoms**: 500 errors, database connection failures
**Causes**:
- PostGIS container not running
- Database credentials incorrect
- Volume mounting issues

**Solutions**:
```bash
# Check database container
docker-compose logs postgis

# Restart database
docker-compose restart postgis

# Verify database connection
docker exec -it gis_postgis psql -U gis -d gis -c "\dt"
```

#### 3. Frontend Not Loading
**Symptoms**: White screen, JavaScript errors
**Causes**:
- Nginx configuration issues
- Frontend build problems
- Port conflicts

**Solutions**:
```bash
# Check web container
docker-compose logs web

# Restart web service
docker-compose restart web

# Verify port availability
netstat -an | grep 3000
```

### Debug Commands
```bash
# View all container logs
docker-compose logs

# Execute commands in containers
docker exec -it gis_server python -c "import psycopg2; print('DB OK')"
docker exec -it gis_web nginx -t

# Check container resources
docker stats

# Access container shell
docker exec -it gis_server /bin/bash
docker exec -it gis_web /bin/bash
```

### Performance Optimization
1. **Enable Redis Caching**: Ensure Redis is running and configured
2. **Database Indexing**: Add spatial indexes on geometry columns
3. **Query Optimization**: Use prepared statements and connection pooling
4. **Frontend Caching**: Implement browser caching for static assets

---

## API Response Examples

### Successful Search Response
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
        "energy_label": "A"
      }
    }
  ],
  "search_type": "exact_address",
  "parsed": {
    "street": "Jaagmeent",
    "number": "106",
    "city": "Almere"
  }
}
```

### Error Response
```json
{
  "detail": "Not authenticated",
  "status_code": 401
}
```

---

## Conclusion

This GIS Portal provides a robust, scalable solution for Dutch spatial data management. The system architecture ensures high performance, security, and maintainability. The comprehensive API design allows for easy integration with other systems, while the modern frontend provides an intuitive user experience.

For additional support or questions, refer to the troubleshooting section or contact the development team.

---

## Appendix

### File Structure
```
gis-portal/
├── docker-compose.yml          # Container orchestration
├── server/                     # Backend services
│   ├── main.py                # Main FastAPI application
│   ├── auth.py                # Authentication logic
│   ├── enhanced_search.py     # Search engine
│   ├── real_data_loader.py    # Data loading utilities
│   └── requirements.txt       # Python dependencies
├── web/                       # Frontend application
│   ├── index.html             # Main application
│   ├── nginx.conf             # Nginx configuration
│   └── Dockerfile             # Frontend container
├── sample_data/               # Sample datasets
├── web_models/                # 3D model files
└── converted_models/           # Processed BIM models
```

### Environment Variables
```bash
DATABASE_URL=postgresql://gis:gis@postgis:5432/gis
REDIS_HOST=redis
REDIS_PORT=6379
SECRET_KEY=your-super-secret-key-change-in-production
SEARCH_DEFAULT_RADIUS_M=10000
```

### Dependencies
- **Backend**: FastAPI, PostgreSQL, Redis, psycopg2, spaCy
- **Frontend**: Leaflet, Three.js, HTML5, CSS3, JavaScript ES6+
- **Infrastructure**: Docker, Nginx, PostGIS
