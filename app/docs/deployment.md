# Deployment Guide

## Overview

This guide covers deploying the Vocalytics platform to production.

---

## Architecture

```
┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│   CDN       │────▶│   Frontend  │────▶│   API       │
│  (Static)   │     │  (Vercel)   │     │  (FastAPI)  │
└─────────────┘     └─────────────┘     └──────┬──────┘
                                                │
                       ┌─────────────┐         │
                       │   Redis     │◀────────┤
                       │  (Queue)    │         │
                       └─────────────┘         │
                                                │
                       ┌─────────────┐         │
                       │ PostgreSQL  │◀────────┤
                       │  (Database) │         │
                       └─────────────┘         │
                                                │
                       ┌─────────────┐         │
                       │   MinIO/S3  │◀────────┘
                       │  (Storage)  │
                       └─────────────┘
```

---

## Local Development

### Prerequisites

- Python 3.11+
- Node.js 18+
- Docker & Docker Compose
- Git

### Setup

```bash
# Clone repository
git clone https://github.com/vocalytics/platform.git
cd platform

# Start infrastructure
docker-compose -f docker-compose.dev.yml up -d

# Setup backend
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
alembic upgrade head

# Run backend
uvicorn app.main:app --reload --port 8000

# Setup frontend (new terminal)
cd frontend
npm install
npm run dev
```

### Services (Development)

| Service | URL | Purpose |
|---------|-----|---------|
| Backend API | http://localhost:8000 | FastAPI app |
| API Docs | http://localhost:8000/docs | Swagger UI |
| Frontend | http://localhost:5173 | React app |
| PostgreSQL | localhost:5432 | Database |
| Redis | localhost:6379 | Job queue |
| MinIO | http://localhost:9000 | File storage |

---

## Production Deployment

### Option 1: Docker Compose (Single Server)

**Best for**: MVP, small scale (< 1000 users)

#### Server Requirements

- 4 vCPU
- 16 GB RAM
- 100 GB SSD
- Ubuntu 22.04 LTS

#### Setup

```bash
# On production server
ssh user@your-server

# Install Docker
curl -fsSL https://get.docker.com | sh
sudo usermod -aG docker $USER
newgrp docker

# Clone and configure
git clone https://github.com/vocalytics/platform.git
cd platform

# Create environment file
cp .env.example .env
nano .env  # Edit with production values

# Start services
docker-compose -f docker-compose.prod.yml up -d

# Run migrations
docker-compose exec api alembic upgrade head
```

#### docker-compose.prod.yml

```yaml
version: '3.8'

services:
  # Database
  postgres:
    image: postgres:15-alpine
    environment:
      POSTGRES_USER: ${DB_USER}
      POSTGRES_PASSWORD: ${DB_PASSWORD}
      POSTGRES_DB: ${DB_NAME}
    volumes:
      - postgres_data:/var/lib/postgresql/data
    networks:
      - backend
    restart: unless-stopped
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U ${DB_USER}"]
      interval: 10s
      timeout: 5s
      retries: 5

  # Redis for job queue
  redis:
    image: redis:7-alpine
    volumes:
      - redis_data:/data
    networks:
      - backend
    restart: unless-stopped

  # File storage
  minio:
    image: minio/minio:latest
    command: server /data --console-address ":9001"
    environment:
      MINIO_ROOT_USER: ${MINIO_USER}
      MINIO_ROOT_PASSWORD: ${MINIO_PASSWORD}
    volumes:
      - minio_data:/data
    networks:
      - backend
    restart: unless-stopped

  # API
  api:
    build:
      context: ./backend
      dockerfile: Dockerfile.prod
    environment:
      - DATABASE_URL=postgresql://${DB_USER}:${DB_PASSWORD}@postgres:5432/${DB_NAME}
      - REDIS_URL=redis://redis:6379/0
      - MINIO_ENDPOINT=minio:9000
      - MINIO_ACCESS_KEY=${MINIO_USER}
      - MINIO_SECRET_KEY=${MINIO_PASSWORD}
      - OPENAI_API_KEY=${OPENAI_API_KEY}
      - ENVIRONMENT=production
    depends_on:
      postgres:
        condition: service_healthy
      redis:
        condition: service_started
      minio:
        condition: service_started
    networks:
      - backend
    restart: unless-stopped
    deploy:
      replicas: 2

  # Worker for background jobs
  worker:
    build:
      context: ./backend
      dockerfile: Dockerfile.prod
    command: celery -A app.worker worker --loglevel=info --concurrency=2
    environment:
      - DATABASE_URL=postgresql://${DB_USER}:${DB_PASSWORD}@postgres:5432/${DB_NAME}
      - REDIS_URL=redis://redis:6379/0
      - MINIO_ENDPOINT=minio:9000
      - MINIO_ACCESS_KEY=${MINIO_USER}
      - MINIO_SECRET_KEY=${MINIO_PASSWORD}
      - OPENAI_API_KEY=${OPENAI_API_KEY}
    depends_on:
      - redis
      - postgres
    networks:
      - backend
    restart: unless-stopped
    deploy:
      replicas: 2

  # Nginx reverse proxy
  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx/nginx.conf:/etc/nginx/nginx.conf:ro
      - ./nginx/ssl:/etc/nginx/ssl:ro
    depends_on:
      - api
    networks:
      - backend
    restart: unless-stopped

volumes:
  postgres_data:
  redis_data:
  minio_data:

networks:
  backend:
    driver: bridge
```

---

### Option 2: Kubernetes (Scalable)

**Best for**: Production scale, auto-scaling

#### Components

```yaml
# Namespace
apiVersion: v1
kind: Namespace
metadata:
  name: vocalytics

---
# PostgreSQL Deployment
apiVersion: apps/v1
kind: Deployment
metadata:
  name: postgres
  namespace: vocalytics
spec:
  replicas: 1
  selector:
    matchLabels:
      app: postgres
  template:
    metadata:
      labels:
        app: postgres
    spec:
      containers:
      - name: postgres
        image: postgres:15-alpine
        env:
        - name: POSTGRES_USER
          valueFrom:
            secretKeyRef:
              name: db-credentials
              key: username
        - name: POSTGRES_PASSWORD
          valueFrom:
            secretKeyRef:
              name: db-credentials
              key: password
        - name: POSTGRES_DB
          value: vocalytics
        ports:
        - containerPort: 5432
        volumeMounts:
        - name: postgres-storage
          mountPath: /var/lib/postgresql/data
      volumes:
      - name: postgres-storage
        persistentVolumeClaim:
          claimName: postgres-pvc

---
# API Deployment
apiVersion: apps/v1
kind: Deployment
metadata:
  name: api
  namespace: vocalytics
spec:
  replicas: 3
  selector:
    matchLabels:
      app: api
  template:
    metadata:
      labels:
        app: api
    spec:
      containers:
      - name: api
        image: vocalytics/api:latest
        ports:
        - containerPort: 8000
        env:
        - name: DATABASE_URL
          valueFrom:
            secretKeyRef:
              name: api-config
              key: database-url
        - name: REDIS_URL
          valueFrom:
            secretKeyRef:
              name: api-config
              key: redis-url
        resources:
          requests:
            memory: "1Gi"
            cpu: "500m"
          limits:
            memory: "2Gi"
            cpu: "1000m"
        livenessProbe:
          httpGet:
            path: /health
            port: 8000
          initialDelaySeconds: 30
          periodSeconds: 10
        readinessProbe:
          httpGet:
            path: /health
            port: 8000
          initialDelaySeconds: 5
          periodSeconds: 5

---
# API Service
apiVersion: v1
kind: Service
metadata:
  name: api
  namespace: vocalytics
spec:
  selector:
    app: api
  ports:
  - port: 80
    targetPort: 8000
  type: ClusterIP

---
# Horizontal Pod Autoscaler
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: api-hpa
  namespace: vocalytics
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: api
  minReplicas: 3
  maxReplicas: 10
  metrics:
  - type: Resource
    resource:
      name: cpu
      target:
        type: Utilization
        averageUtilization: 70
  - type: Resource
    resource:
      name: memory
      target:
        type: Utilization
        averageUtilization: 80
```

---

## Environment Variables

### Required

| Variable | Description | Example |
|----------|-------------|---------|
| `DATABASE_URL` | PostgreSQL connection string | `postgresql://user:pass@host:5432/db` |
| `REDIS_URL` | Redis connection string | `redis://host:6379/0` |
| `MINIO_ENDPOINT` | MinIO/S3 endpoint | `minio:9000` |
| `MINIO_ACCESS_KEY` | MinIO access key | `minioadmin` |
| `MINIO_SECRET_KEY` | MinIO secret key | `minioadmin` |
| `OPENAI_API_KEY` | OpenAI API key | `sk-...` |

### Optional

| Variable | Description | Default |
|----------|-------------|---------|
| `ENVIRONMENT` | Environment name | `development` |
| `LOG_LEVEL` | Logging level | `INFO` |
| `MAX_FILE_SIZE_MB` | Max upload size | `50` |
| `MAX_AUDIO_DURATION_MIN` | Max audio duration | `10` |
| `CELERY_WORKERS` | Number of Celery workers | `2` |
| `CACHE_TTL_SECONDS` | Cache TTL | `3600` |

---

## SSL/TLS Setup

### Let's Encrypt with Certbot

```bash
# Install Certbot
sudo apt install certbot python3-certbot-nginx

# Obtain certificate
sudo certbot --nginx -d api.vocalytics.io -d www.vocalytics.io

# Auto-renewal
sudo systemctl enable certbot.timer
```

### Nginx Configuration

```nginx
# /etc/nginx/sites-available/vocalytics

upstream api {
    server localhost:8000;
}

server {
    listen 80;
    server_name api.vocalytics.io;
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name api.vocalytics.io;

    ssl_certificate /etc/letsencrypt/live/api.vocalytics.io/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/api.vocalytics.io/privkey.pem;
    ssl_trusted_certificate /etc/letsencrypt/live/api.vocalytics.io/chain.pem;

    # SSL settings
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers ECDHE-ECDSA-AES128-GCM-SHA256:ECDHE-RSA-AES128-GCM-SHA256;
    ssl_prefer_server_ciphers off;
    ssl_session_cache shared:SSL:10m;
    ssl_session_timeout 1d;

    # Security headers
    add_header X-Frame-Options "SAMEORIGIN" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header X-XSS-Protection "1; mode=block" always;

    # API routes
    location /api/ {
        proxy_pass http://api/;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_cache_bypass $http_upgrade;
        
        # Timeouts for long processing
        proxy_read_timeout 300s;
        proxy_connect_timeout 75s;
    }

    # WebSocket
    location /ws/ {
        proxy_pass http://api/ws/;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_set_header Host $host;
    }

    # Static files
    location /static/ {
        alias /var/www/vocalytics/static/;
        expires 1y;
        add_header Cache-Control "public, immutable";
    }
}
```

---

## Monitoring

### Prometheus Metrics

```python
# app/metrics.py
from prometheus_client import Counter, Histogram, Gauge

# Counters
uploads_total = Counter(
    'vocalytics_uploads_total',
    'Total number of uploads',
    ['status']
)

processing_jobs_total = Counter(
    'vocalytics_processing_jobs_total',
    'Total number of processing jobs',
    ['status']
)

# Histograms
processing_duration = Histogram(
    'vocalytics_processing_duration_seconds',
    'Time spent processing audio',
    buckets=[10, 30, 60, 120, 300, 600]
)

# Gauges
active_jobs = Gauge(
    'vocalytics_active_jobs',
    'Number of currently processing jobs'
)
```

### Grafana Dashboard

```json
{
  "dashboard": {
    "title": "Vocalytics",
    "panels": [
      {
        "title": "Upload Rate",
        "targets": [
          {
            "expr": "rate(vocalytics_uploads_total[5m])"
          }
        ]
      },
      {
        "title": "Processing Duration",
        "targets": [
          {
            "expr": "histogram_quantile(0.95, vocalytics_processing_duration_seconds_bucket)"
          }
        ]
      },
      {
        "title": "Active Jobs",
        "targets": [
          {
            "expr": "vocalytics_active_jobs"
          }
        ]
      }
    ]
  }
}
```

---

## Backup Strategy

### Database Backup

```bash
#!/bin/bash
# backup.sh

BACKUP_DIR="/backups/postgres"
DATE=$(date +%Y%m%d_%H%M%S)

# Create backup
docker exec postgres pg_dump -U vocalytics vocalytics > "$BACKUP_DIR/backup_$DATE.sql"

# Compress
gzip "$BACKUP_DIR/backup_$DATE.sql"

# Upload to S3
aws s3 cp "$BACKUP_DIR/backup_$DATE.sql.gz" s3://vocalytics-backups/postgres/

# Clean old backups (keep 30 days)
find "$BACKUP_DIR" -name "backup_*.sql.gz" -mtime +30 -delete
```

### Cron Job

```bash
# Run daily at 2 AM
0 2 * * * /opt/vocalytics/scripts/backup.sh >> /var/log/vocalytics/backup.log 2>&1
```

---

## Troubleshooting

### Common Issues

#### 1. Processing Stuck

```bash
# Check Celery worker logs
docker-compose logs -f worker

# Restart workers
docker-compose restart worker

# Check Redis queue
redis-cli LLEN celery
```

#### 2. Database Connection Failed

```bash
# Check PostgreSQL status
docker-compose ps postgres
docker-compose logs postgres

# Verify connection string
python -c "import sqlalchemy; engine = sqlalchemy.create_engine('$DATABASE_URL'); engine.connect()"
```

#### 3. Out of Memory

```bash
# Check memory usage
free -h
docker stats

# Reduce worker concurrency
# In docker-compose.yml: --concurrency=1
```

#### 4. Disk Space Full

```bash
# Check disk usage
df -h
du -sh /var/lib/docker/*

# Clean Docker
docker system prune -a
docker volume prune
```

---

## Scaling Guide

### When to Scale

| Metric | Threshold | Action |
|--------|-----------|--------|
| CPU | > 70% for 5 min | Add API replicas |
| Memory | > 80% for 5 min | Add RAM or workers |
| Queue depth | > 100 jobs | Add worker replicas |
| Response time | > 500ms p95 | Add API replicas |

### Scaling Commands

```bash
# Docker Compose
docker-compose up -d --scale api=4 --scale worker=4

# Kubernetes
kubectl scale deployment api --replicas=5 -n vocalytics
kubectl scale deployment worker --replicas=5 -n vocalytics
```

---

## Security Checklist

- [ ] Change all default passwords
- [ ] Enable SSL/TLS
- [ ] Configure firewall (allow only 80, 443)
- [ ] Set up fail2ban
- [ ] Regular security updates
- [ ] Database encryption at rest
- [ ] Encrypted backups
- [ ] API rate limiting enabled
- [ ] CORS properly configured
- [ ] No secrets in code (use environment variables)
