# GIS Portal Cloud Deployment Guide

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
