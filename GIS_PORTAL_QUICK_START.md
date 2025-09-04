# GIS Portal - Quick Start Guide

## 🚀 Get Started in 5 Minutes

This guide will help you get the GIS Portal running on your local machine quickly.

---

## Prerequisites

- **Docker Desktop** - [Download here](https://www.docker.com/products/docker-desktop/)
- **Git** - [Download here](https://git-scm.com/downloads)
- **4GB RAM** available for containers

---

## Quick Setup

### 1. Clone the Repository
```bash
git clone <your-repository-url>
cd gis-portal
```

### 2. Start All Services
```bash
docker-compose up -d
```

### 3. Wait for Services to Start
```bash
# Check status
docker-compose ps

# Watch logs
docker-compose logs -f
```

### 4. Access the Application
- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs
- **Database Admin**: http://localhost:5050 (admin@example.com / admin123)

---

## 🔐 First Login

**Default Credentials:**
- **Username**: `admin`
- **Password**: `admin123`

---

## 🧪 Test the System

### Quick Test Script
```bash
# Run the comprehensive test
python test_web_interface.py
```

### Manual Testing
1. Open http://localhost:3000
2. Login with admin/admin123
3. Try searching for "jaagmeent 106"
4. Check if results appear on the map

---

## 📁 Project Structure

```
gis-portal/
├── docker-compose.yml          # Container configuration
├── server/                     # Backend API (FastAPI)
│   ├── main.py                # Main application
│   ├── auth.py                # Authentication
│   └── requirements.txt       # Python dependencies
├── web/                       # Frontend (HTML/JS)
│   ├── index.html             # Main application
│   └── nginx.conf             # Web server config
├── sample_data/               # Sample datasets
└── web_models/                # 3D model files
```

---

## 🔧 Common Commands

### Start/Stop Services
```bash
# Start all services
docker-compose up -d

# Stop all services
docker-compose down

# Restart specific service
docker-compose restart server
```

### View Logs
```bash
# All services
docker-compose logs

# Specific service
docker-compose logs -f server
docker-compose logs -f web

# Last 50 lines
docker-compose logs --tail=50 server
```

### Check Status
```bash
# Service status
docker-compose ps

# Resource usage
docker stats

# Disk usage
docker system df
```

---

## 🐛 Troubleshooting

### Service Won't Start?
```bash
# Check Docker Desktop is running
docker info

# Check port conflicts
netstat -an | grep :3000
netstat -an | grep :8000

# Check logs
docker-compose logs
```

### Search Not Working?
```bash
# Check backend logs
docker-compose logs server | grep "real-search"

# Test API directly
curl -X POST "http://localhost:8000/real-search" \
  -H "Content-Type: application/json" \
  -d '{"query":"test"}'
```

### Database Issues?
```bash
# Check database status
docker exec gis_postgis psql -U gis -d gis -c "SELECT version();"

# Restart database
docker-compose restart postgis
```

---

## 🔄 Development Workflow

### 1. Make Code Changes
Edit files in `server/` or `web/` directories.

### 2. Restart Services
```bash
# Restart backend for Python changes
docker-compose restart server

# Restart frontend for HTML/JS changes
docker-compose restart web
```

### 3. Test Changes
```bash
# Run tests
python test_web_interface.py

# Check logs
docker-compose logs -f server
```

---

## 📊 Monitoring

### Health Check
```bash
# API health
curl http://localhost:8000/health

# Frontend health
curl http://localhost:3000
```

### Performance
```bash
# Container resources
docker stats

# Database performance
docker exec gis_postgis psql -U gis -d gis -c "
SELECT query, mean_time, calls 
FROM pg_stat_statements 
ORDER BY mean_time DESC 
LIMIT 5;
"
```

---

## 🚀 Next Steps

1. **Explore the API**: Visit http://localhost:8000/docs
2. **Customize the Frontend**: Edit `web/index.html`
3. **Add New Endpoints**: Modify `server/main.py`
4. **Import Your Data**: Add data to `sample_data/` directory
5. **Deploy to Production**: Follow the deployment guide

---

## 📚 Additional Resources

- **Full Documentation**: `GIS_PORTAL_DOCUMENTATION.md`
- **API Reference**: `GIS_PORTAL_API_REFERENCE.md`
- **Deployment Guide**: `GIS_PORTAL_DEPLOYMENT_GUIDE.md`
- **Test Scripts**: Various `test_*.py` files

---

## 🆘 Need Help?

### Common Issues
- **Port 3000/8000 already in use**: Stop other services using these ports
- **Docker out of memory**: Increase Docker Desktop memory limit
- **Permission denied**: Run Docker commands with appropriate privileges

### Debug Commands
```bash
# Full system check
docker-compose ps && docker system df && docker stats --no-stream

# Service connectivity
curl -v http://localhost:8000/health
curl -v http://localhost:3000

# Database connectivity
docker exec gis_postgis pg_isready -U gis -d gis
```

---

## 🎯 Success Checklist

- [ ] Docker Desktop running
- [ ] All containers started (`docker-compose ps` shows all services as "Up")
- [ ] Frontend accessible at http://localhost:3000
- [ ] Backend API accessible at http://localhost:8000
- [ ] Login successful with admin/admin123
- [ ] Search functionality working
- [ ] Map displaying data

---

## 🚀 Ready to Go!

You now have a fully functional GIS Portal running locally. Start exploring the codebase, making changes, and building new features!

For production deployment, refer to the deployment guide. For detailed API information, check the API reference documentation.
