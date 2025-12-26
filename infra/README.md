# Trackwise Infrastructure

This directory contains the infrastructure configuration for local development.

## Services

### PostgreSQL
- **Port:** 5432
- **Database:** trackwise
- **User:** trackwise
- **Password:** trackwise123

### Redis
- **Port:** 6379
- **Persistence:** Enabled (AOF)

### MinIO (S3-compatible storage)
- **API Port:** 9000
- **Console Port:** 9001
- **Root User:** minioadmin
- **Root Password:** miniopass123
- **Console URL:** http://localhost:9001

## Commands

Start all services:
```bash
docker-compose up -d
```

Stop all services:
```bash
docker-compose down
```

Stop and remove volumes (deletes all data):
```bash
docker-compose down -v
```

View logs:
```bash
docker-compose logs -f [service-name]
```

Check status:
```bash
docker-compose ps
```

## Connecting to Services

### PostgreSQL
```bash
# Using psql
psql -h localhost -U trackwise -d trackwise

# Connection string
postgresql://trackwise:trackwise123@localhost:5432/trackwise
```

### Redis
```bash
# Using redis-cli
redis-cli -h localhost -p 6379

# Or from docker
docker exec -it trackwise-redis redis-cli
```

### MinIO
Open http://localhost:9001 in your browser and login with:
- Username: minioadmin
- Password: miniopass123

