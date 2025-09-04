# 🗺️ GIS Portal - Dutch Spatial Data Management System

A comprehensive Geographic Information System designed for Dutch spatial data management, featuring advanced mapping capabilities, intelligent search functionality, and 3D BIM integration.

## ✨ Features

- **🌍 Interactive Mapping**: Leaflet-based map interface with multiple data layers
- **🔍 Smart Search**: NLP-powered search with context-aware routing
- **📊 Real-time Data**: Live data from Dutch spatial databases
- **🏗️ 3D BIM Integration**: Support for Building Information Modeling
- **🔐 Role-based Access Control**: Multi-level user permissions
- **⚡ Performance**: Redis-based caching and optimized queries
- **📱 Mobile Responsive**: Optimized for various device sizes

## 🚀 Quick Start

### Prerequisites
- Docker Desktop
- 4GB RAM available
- Git

### Get Started in 5 Minutes
```bash
# Clone the repository
git clone <your-repository-url>
cd gis-portal

# Start all services
docker-compose up -d

# Access the application
# Frontend: http://localhost:3000
# Backend: http://localhost:8000
# API Docs: http://localhost:8000/docs
```

**Default Login**: `admin` / `admin123`

📖 **[Full Quick Start Guide](GIS_PORTAL_QUICK_START.md)**

## 🏗️ Architecture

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

## 📚 Documentation

| Document | Description |
|----------|-------------|
| **[📖 Main Documentation](GIS_PORTAL_DOCUMENTATION.md)** | Comprehensive system overview, architecture, and data flow |
| **[🔌 API Reference](GIS_PORTAL_API_REFERENCE.md)** | Complete API endpoint documentation with examples |
| **[🚀 Quick Start Guide](GIS_PORTAL_QUICK_START.md)** | Get up and running in 5 minutes |
| **[☁️ Deployment Guide](GIS_PORTAL_DEPLOYMENT_GUIDE.md)** | Production deployment and operations |

## 🔧 Technology Stack

### Backend
- **FastAPI**: Modern Python web framework
- **PostgreSQL + PostGIS**: Spatial database
- **Redis**: Caching layer
- **JWT**: Authentication
- **spaCy**: NLP for search

### Frontend
- **Leaflet**: Interactive mapping
- **Three.js**: 3D visualization
- **HTML5/CSS3**: Modern web standards
- **JavaScript ES6+**: Modern JavaScript

### Infrastructure
- **Docker**: Containerization
- **Nginx**: Reverse proxy
- **Docker Compose**: Orchestration

## 📊 Data Types

### Core Spatial Data
- **PAND Gebieden**: Flood areas and risk zones
- **VBO Objects**: Residential and commercial buildings
- **Infrastructure**: Utilities and assets
- **Maintenance Records**: Building maintenance data

### Search Capabilities
- **Address Search**: Exact street + number matching
- **Postal Code**: Area-based queries
- **Building Type**: Property classification
- **Spatial Queries**: Proximity and area searches

## 🧪 Testing

### Automated Testing
```bash
# Test search functionality
python test_web_interface.py

# Test API endpoints
python test_api_endpoint.py

# Comprehensive system test
python comprehensive_gis_portal_test.py
```

### Manual Testing
1. Open http://localhost:3000
2. Login with admin/admin123
3. Search for "jaagmeent 106"
4. Verify results appear on map

## 🔐 Authentication & Security

- **JWT-based authentication** with 30-minute expiration
- **Role-based access control** (ADMIN, INSPECTOR, ANALYST, USER)
- **CORS protection** for cross-origin requests
- **Input validation** with Pydantic models
- **SQL injection protection** with parameterized queries

## 📈 Performance Features

- **Redis caching** for search results and queries
- **Database indexing** for spatial and text searches
- **Connection pooling** for database efficiency
- **Gzip compression** for API responses
- **Optimized spatial queries** using PostGIS

## 🌐 API Endpoints

### Core Endpoints
- `POST /login` - User authentication
- `POST /real-search` - Smart search router
- `GET /pand-gebieden` - Flood area data
- `GET /vbo-objects` - Building data
- `GET /stats` - System statistics

### Search Types
- Exact address matching
- Postal code queries
- Building type searches
- Spatial proximity searches
- NLP-powered query parsing

## 🚀 Deployment

### Development
```bash
docker-compose up -d
```

### Production
- Follow the [Deployment Guide](GIS_PORTAL_DEPLOYMENT_GUIDE.md)
- Configure environment variables
- Set up SSL certificates
- Implement monitoring and logging
- Configure backup strategies

## 🔍 Troubleshooting

### Common Issues
1. **Search not working**: Check authentication and backend logs
2. **Database connection**: Verify PostGIS container status
3. **Frontend issues**: Check Nginx configuration and logs

### Debug Commands
```bash
# Check service status
docker-compose ps

# View logs
docker-compose logs -f server

# Test API health
curl http://localhost:8000/health
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

### Getting Help
- Check the [troubleshooting section](#-troubleshooting)
- Review container logs
- Use the provided test scripts
- Consult the comprehensive documentation

### Contact
- **Issues**: Create a GitHub issue
- **Documentation**: Check the docs folder
- **Community**: Join our discussions

## 🎯 Roadmap

### Upcoming Features
- [ ] Enhanced 3D visualization
- [ ] Mobile app development
- [ ] Advanced analytics dashboard
- [ ] Integration with external GIS services
- [ ] Machine learning for predictive analytics

### Recent Updates
- ✅ Smart search with NLP
- ✅ 3D BIM integration
- ✅ Role-based access control
- ✅ Performance optimization
- ✅ Comprehensive testing suite

---

## 🚀 Ready to Get Started?

1. **Quick Start**: Follow the [5-minute setup guide](GIS_PORTAL_QUICK_START.md)
2. **Explore**: Check out the [main documentation](GIS_PORTAL_DOCUMENTATION.md)
3. **Develop**: Use the [API reference](GIS_PORTAL_API_REFERENCE.md)
4. **Deploy**: Follow the [production deployment guide](GIS_PORTAL_DEPLOYMENT_GUIDE.md)

**Happy mapping! 🗺️✨**


