#!/usr/bin/env python3
"""
Deploy GIS Portal to Cloud for External Sharing
"""

import os
import subprocess
import json
import requests
from pathlib import Path

class CloudDeployer:
    def __init__(self):
        self.project_name = "gis-portal"
        self.ports = {
            "web": 3000,
            "api": 8000,
            "postgis": 5432,
            "redis": 6379,
            "pgadmin": 5050
        }
    
    def create_docker_compose_production(self):
        """Create production-ready docker-compose.yml"""
        production_compose = f"""version: '3.8'

services:
  postgis:
    image: postgis/postgis:15-3.4
    container_name: {self.project_name}_postgis
    environment:
      POSTGRES_DB: gis
      POSTGRES_USER: gis
      POSTGRES_PASSWORD: gis
    volumes:
      - postgis_data:/var/lib/postgresql/data
      - ./db/init:/docker-entrypoint-initdb.d
    ports:
      - "5432:5432"
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U gis -d gis"]
      interval: 30s
      timeout: 10s
      retries: 3

  redis:
    image: redis:7-alpine
    container_name: {self.project_name}_redis
    ports:
      - "6379:6379"
    healthcheck:
      test: ["CMD", "redis-cli", "ping"]
      interval: 30s
      timeout: 10s
      retries: 3

  server:
    build:
      context: ./server
      dockerfile: Dockerfile
    container_name: {self.project_name}_server
    environment:
      - DATABASE_URL=postgresql://gis:gis@postgis:5432/gis
      - REDIS_URL=redis://redis:6379
      - SECRET_KEY=your-secret-key-here-change-this
    volumes:
      - ./sample_data:/app/sample_data:ro
    ports:
      - "8000:8000"
    depends_on:
      postgis:
        condition: service_healthy
      redis:
        condition: service_healthy

  web:
    build:
      context: ./web
      dockerfile: Dockerfile
    container_name: {self.project_name}_web
    ports:
      - "3000:80"
    depends_on:
      - server

  pgadmin:
    image: dpage/pgadmin4:8.10
    container_name: {self.project_name}_pgadmin
    environment:
      PGADMIN_DEFAULT_EMAIL: admin@gisportal.com
      PGADMIN_DEFAULT_PASSWORD: admin123
    ports:
      - "5050:80"
    depends_on:
      - postgis

volumes:
  postgis_data:
"""
        
        with open("docker-compose.production.yml", "w") as f:
            f.write(production_compose)
        
        print("✅ Created docker-compose.production.yml")
    
    def create_nginx_config(self):
        """Create nginx configuration for production"""
        nginx_config = """server {
    listen 80;
    server_name _;
    
    # Frontend
    location / {
        proxy_pass http://web:80;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
    
    # API
    location /api/ {
        proxy_pass http://server:8000/;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
    
    # Health check
    location /health {
        proxy_pass http://server:8000/health;
        proxy_set_header Host $host;
    }
}
"""
        
        os.makedirs("nginx", exist_ok=True)
        with open("nginx/nginx.conf", "w") as f:
            f.write(nginx_config)
        
        print("✅ Created nginx configuration")
    
    def create_deployment_guide(self):
        """Create deployment guide"""
        guide = """# GIS Portal Cloud Deployment Guide

## Quick Deployment Options

### Option 1: Railway (Recommended - Free Tier)
1. Install Railway CLI: `npm install -g @railway/cli`
2. Login: `railway login`
3. Initialize: `railway init`
4. Deploy: `railway up`

### Option 2: Render (Free Tier)
1. Connect your GitHub repository
2. Create a new Web Service
3. Set build command: `docker-compose -f docker-compose.production.yml up --build`
4. Set start command: `docker-compose -f docker-compose.production.yml up`

### Option 3: DigitalOcean App Platform
1. Create a new App
2. Connect your repository
3. Use the docker-compose.production.yml file
4. Deploy

### Option 4: AWS ECS
1. Create ECS cluster
2. Create task definition from docker-compose.production.yml
3. Deploy service

### Option 5: Google Cloud Run
1. Build and push Docker images
2. Deploy using Cloud Run
3. Set up load balancer

## Environment Variables to Set
- SECRET_KEY: Generate a secure random key
- DATABASE_URL: Your PostgreSQL connection string
- REDIS_URL: Your Redis connection string

## Security Considerations
1. Change default passwords
2. Use HTTPS in production
3. Set up proper firewall rules
4. Enable authentication
5. Regular backups

## Monitoring
- Set up health checks
- Monitor resource usage
- Set up logging
- Configure alerts

## Backup Strategy
- Database backups
- File system backups
- Configuration backups
"""
        
        with open("DEPLOYMENT_GUIDE.md", "w") as f:
            f.write(guide)
        
        print("✅ Created deployment guide")
    
    def create_railway_config(self):
        """Create Railway configuration"""
        railway_config = {
            "build": {
                "builder": "DOCKERFILE",
                "dockerfilePath": "Dockerfile"
            },
            "deploy": {
                "startCommand": "docker-compose -f docker-compose.production.yml up",
                "healthcheckPath": "/health",
                "healthcheckTimeout": 300,
                "restartPolicyType": "ON_FAILURE"
            }
        }
        
        with open("railway.json", "w") as f:
            json.dump(railway_config, f, indent=2)
        
        print("✅ Created Railway configuration")
    
    def create_render_config(self):
        """Create Render configuration"""
        render_config = {
            "services": [
                {
                    "type": "web",
                    "name": "gis-portal",
                    "env": "docker",
                    "buildCommand": "docker-compose -f docker-compose.production.yml build",
                    "startCommand": "docker-compose -f docker-compose.production.yml up",
                    "healthCheckPath": "/health"
                }
            ]
        }
        
        with open("render.yaml", "w") as f:
            json.dump(render_config, f, indent=2)
        
        print("✅ Created Render configuration")
    
    def create_github_actions(self):
        """Create GitHub Actions for automated deployment"""
        actions_dir = Path(".github/workflows")
        actions_dir.mkdir(parents=True, exist_ok=True)
        
        workflow = """name: Deploy GIS Portal

on:
  push:
    branches: [ main ]
  pull_request:
    branches: [ main ]

jobs:
  deploy:
    runs-on: ubuntu-latest
    
    steps:
    - uses: actions/checkout@v3
    
    - name: Set up Docker Buildx
      uses: docker/setup-buildx-action@v2
    
    - name: Build and push Docker images
      uses: docker/build-push-action@v4
      with:
        context: .
        push: true
        tags: ${{ secrets.DOCKER_REGISTRY }}/gis-portal:latest
    
    - name: Deploy to Railway
      if: github.ref == 'refs/heads/main'
      uses: railway/deploy@v1
      with:
        service: gis-portal
        token: ${{ secrets.RAILWAY_TOKEN }}
"""
        
        with open(actions_dir / "deploy.yml", "w") as f:
            f.write(workflow)
        
        print("✅ Created GitHub Actions workflow")
    
    def create_shared_link_script(self):
        """Create script to generate shareable links"""
        script = """#!/usr/bin/env python3
\"\"\"
Generate shareable links for GIS Portal
\"\"\"

import requests
import json
import time
from datetime import datetime, timedelta

def create_shareable_link():
    \"\"\"Create a temporary shareable link\"\"\"
    
    # This would integrate with services like ngrok, localtunnel, or cloudflare tunnel
    print("🔗 Creating shareable link...")
    
    # For now, show local network options
    print("\\n📱 Local Network Sharing:")
    print("   If your friend is on the same WiFi/network:")
    print("   Frontend: http://192.168.100.217:3000")
    print("   API: http://192.168.100.217:8000")
    print("   Login: admin/admin123")
    
    print("\\n🌐 External Sharing Options:")
    print("   1. Use ngrok: ngrok http 3000")
    print("   2. Use localtunnel: npx localtunnel --port 3000")
    print("   3. Deploy to cloud (see DEPLOYMENT_GUIDE.md)")
    
    print("\\n📋 Quick Test Commands:")
    print("   # Test if accessible locally:")
    print("   curl http://localhost:3000")
    print("   curl http://localhost:8000/health")
    
    print("\\n🔧 Setup Instructions for Friend:")
    print("   1. Open the provided URL in browser")
    print("   2. Login with: admin / admin123")
    print("   3. Try these search queries:")
    print("      - Oevergriend")
    print("      - 1356EC")
    print("      - Almere")
    print("      - Complex 1120+1272")
    print("      - Bouwblok 1120")

if __name__ == "__main__":
    create_shareable_link()
"""
        
        with open("create_shareable_link.py", "w") as f:
            f.write(script)
        
        print("✅ Created shareable link script")

def main():
    print("🚀 Setting up Cloud Deployment for GIS Portal...")
    
    deployer = CloudDeployer()
    
    # Create all deployment files
    deployer.create_docker_compose_production()
    deployer.create_nginx_config()
    deployer.create_deployment_guide()
    deployer.create_railway_config()
    deployer.create_render_config()
    deployer.create_github_actions()
    deployer.create_shared_link_script()
    
    print("\\n✅ Cloud deployment setup completed!")
    print("\\n📋 Next Steps:")
    print("   1. For local network sharing: http://192.168.100.217:3000")
    print("   2. For external sharing: Run 'python create_shareable_link.py'")
    print("   3. For cloud deployment: Follow DEPLOYMENT_GUIDE.md")
    print("   4. For quick external link: Install ngrok and run 'ngrok http 3000'")

if __name__ == "__main__":
    main()
