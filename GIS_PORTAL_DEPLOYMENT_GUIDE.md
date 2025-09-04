# GIS Portal - Deployment & Operations Guide

## Production Deployment

### Infrastructure Requirements
- **Web Server**: 2 CPU, 4GB RAM, 50GB Storage
- **API Server**: 4 CPU, 8GB RAM, 100GB Storage  
- **Database**: 4 CPU, 16GB RAM, 500GB Storage
- **Cache**: 2 CPU, 4GB RAM, 20GB Storage

### Production Docker Compose
```yaml
version: '3.9'

services:
  postgis:
    image: postgis/postgis:15-3.4
    container_name: gis_postgis_prod
    environment:
      POSTGRES_DB: ${POSTGRES_DB}
      POSTGRES_USER: ${POSTGRES_USER}
      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD}
    ports:
      - "127.0.0.1:5432:5432"
    volumes:
      - postgis_data:/var/lib/postgresql/data
    restart: unless-stopped

  redis:
    image: redis:7-alpine
    container_name: gis_redis_prod
    command: redis-server --requirepass ${REDIS_PASSWORD}
    ports:
      - "127.0.0.1:6379:6379"
    volumes:
      - redis_data:/data
    restart: unless-stopped

  server:
    build: ./server
    container_name: gis_server_prod
    environment:
      DATABASE_URL: ${DATABASE_URL}
      REDIS_HOST: redis
      SECRET_KEY: ${SECRET_KEY}
      ENVIRONMENT: production
    ports:
      - "127.0.0.1:8000:8000"
    depends_on:
      - postgis
      - redis
    restart: unless-stopped

  web:
    build: ./web
    container_name: gis_web_prod
    ports:
      - "127.0.0.1:80:80"
    depends_on:
      - server
    restart: unless-stopped

volumes:
  postgis_data:
  redis_data:
```

### Environment Variables (.env.production)
```bash
POSTGRES_DB=gis_production
POSTGRES_USER=gis_prod_user
POSTGRES_PASSWORD=your-secure-password
DATABASE_URL=postgresql://gis_prod_user:your-secure-password@postgis:5432/gis_production
REDIS_PASSWORD=your-redis-password
SECRET_KEY=your-production-secret-key
ENVIRONMENT=production
CORS_ORIGINS=https://your-domain.com
```

## Security Hardening

### Container Security
- Use non-root users in containers
- Bind services to localhost only
- Implement proper SSL/TLS
- Regular security updates

### Network Security
- Firewall configuration
- SSL certificates (Let's Encrypt)
- Rate limiting
- CORS restrictions

## Monitoring & Logging

### Health Checks
```bash
# Check service status
docker-compose ps

# View logs
docker-compose logs -f server
docker-compose logs -f web

# Health endpoint
curl http://localhost:8000/health
```

### Log Management
- Rotate logs daily
- Retain logs for 30 days
- Monitor for errors
- Centralized logging

## Backup & Recovery

### Database Backup
```bash
#!/bin/bash
# backup.sh
DATE=$(date +%Y%m%d_%H%M%S)
docker exec gis_postgis_prod pg_dump -U gis_prod_user gis_production > backup_$DATE.sql
gzip backup_$DATE.sql
```

### Backup Schedule
- Daily backups at 2 AM
- 30-day retention
- Test recovery monthly

## Performance Optimization

### Database Optimization
```sql
-- Create indexes
CREATE INDEX idx_vbo_objects_postal_code ON vbo_objects(postal_code);
CREATE INDEX idx_vbo_objects_geometry ON vbo_objects USING GIST(geometry);
CREATE INDEX idx_pand_gebieden_geometry ON pand_gebieden USING GIST(geometry);

-- Optimize PostgreSQL
shared_buffers = 256MB
effective_cache_size = 1GB
work_mem = 4MB
```

### Application Optimization
- Enable Gzip compression
- Redis caching
- Connection pooling
- Query optimization

## Scaling

### Horizontal Scaling
```yaml
# Scale API servers
docker-compose up -d --scale server=3

# Load balancer configuration
upstream api_backend {
    server server1:8000;
    server server2:8000;
    server server3:8000;
}
```

### Database Scaling
- Read replicas
- Connection pooling
- Query optimization
- Proper indexing

## Maintenance

### Regular Tasks
- **Daily**: Health checks, log review
- **Weekly**: Database maintenance, security updates
- **Monthly**: Performance analysis, backup verification

### Update Procedures
```bash
# 1. Backup
./backup.sh

# 2. Update code
git pull origin main

# 3. Rebuild and restart
docker-compose build --no-cache
docker-compose up -d

# 4. Verify
curl -f http://localhost/health
```

## Troubleshooting

### Common Issues
1. **High Memory Usage**: Restart services, check for leaks
2. **Database Issues**: Check connections, restart PostGIS
3. **Slow Performance**: Monitor queries, optimize indexes

### Debug Commands
```bash
# Check resources
docker stats
docker system df

# Database performance
docker exec gis_postgis_prod psql -U gis_prod_user -d gis_production -c "SELECT * FROM pg_stat_statements ORDER BY mean_time DESC LIMIT 10;"

# Network issues
netstat -an | grep :8000
```

## Disaster Recovery

### Recovery Plan
- **RTO**: 4 hours for critical systems
- **RPO**: 1 hour for database
- Automated backups
- Documented procedures

### Recovery Steps
1. Stop affected services
2. Restore from backup
3. Verify data integrity
4. Restart services
5. Test functionality

## Conclusion

This guide covers essential deployment and operations aspects. Regular monitoring, maintenance, and testing ensure system reliability and performance.
