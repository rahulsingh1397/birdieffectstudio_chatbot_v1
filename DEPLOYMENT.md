# Deployment Guide

Production deployment guide for Birdieffect Studios AI Chatbot.

## Deployment Options

### Option 1: Docker Deployment (Recommended)

#### Prerequisites
- Docker 20.10+
- Docker Compose 2.0+
- 16GB+ RAM for production

#### Step 1: Create Dockerfiles

**backend/Dockerfile**:
```dockerfile
FROM python:3.10-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY . .

# Expose port
EXPOSE 8000

# Run application
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "4"]
```

**frontend/Dockerfile**:
```dockerfile
FROM node:18-alpine AS builder

WORKDIR /app

# Copy package files
COPY package*.json ./
RUN npm ci

# Copy source
COPY . .

# Build
RUN npm run build

# Production image
FROM nginx:alpine

# Copy built files
COPY --from=builder /app/dist /usr/share/nginx/html

# Copy nginx config
COPY nginx.conf /etc/nginx/conf.d/default.conf

EXPOSE 80

CMD ["nginx", "-g", "daemon off;"]
```

#### Step 2: Create Docker Compose

**docker-compose.yml**:
```yaml
version: '3.8'

services:
  ollama:
    image: ollama/ollama:latest
    ports:
      - "11434:11434"
    volumes:
      - ollama_data:/root/.ollama
    deploy:
      resources:
        reservations:
          devices:
            - driver: nvidia
              count: 1
              capabilities: [gpu]
    restart: unless-stopped

  backend:
    build: ./backend
    ports:
      - "8000:8000"
    environment:
      - OLLAMA_BASE_URL=http://ollama:11434
      - OLLAMA_MODEL=llama3.2
    depends_on:
      - ollama
    volumes:
      - ./backend/chroma_db:/app/chroma_db
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/health"]
      interval: 30s
      timeout: 10s
      retries: 3

  frontend:
    build: ./frontend
    ports:
      - "80:80"
    environment:
      - VITE_API_URL=http://backend:8000
    depends_on:
      - backend
    restart: unless-stopped

volumes:
  ollama_data:
```

#### Step 3: Deploy

```bash
# Pull Ollama model first
docker-compose run ollama ollama pull llama3.2

# Start all services
docker-compose up -d

# Check status
docker-compose ps

# View logs
docker-compose logs -f
```

### Option 2: Cloud VM Deployment

#### AWS EC2 / Google Cloud / Azure VM

**Instance Requirements**:
- **CPU**: 8+ cores
- **RAM**: 16GB+ (32GB recommended)
- **GPU**: Optional but recommended (NVIDIA T4 or better)
- **Storage**: 50GB+ SSD
- **OS**: Ubuntu 22.04 LTS

#### Setup Script

```bash
#!/bin/bash

# Update system
sudo apt update && sudo apt upgrade -y

# Install Python 3.10
sudo apt install -y python3.10 python3.10-venv python3-pip

# Install Node.js 18
curl -fsSL https://deb.nodesource.com/setup_18.x | sudo -E bash -
sudo apt install -y nodejs

# Install Ollama
curl -fsSL https://ollama.ai/install.sh | sh

# Install Nginx
sudo apt install -y nginx

# Clone repository
git clone <your-repo-url>
cd Birdieffect_Chatbot

# Setup backend
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Pull LLM model
ollama pull llama3.2

# Setup systemd service for backend
sudo tee /etc/systemd/system/chatbot-backend.service > /dev/null <<EOF
[Unit]
Description=Chatbot Backend
After=network.target

[Service]
Type=simple
User=$USER
WorkingDirectory=$(pwd)
Environment="PATH=$(pwd)/venv/bin"
ExecStart=$(pwd)/venv/bin/uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4
Restart=always

[Install]
WantedBy=multi-user.target
EOF

# Start backend service
sudo systemctl daemon-reload
sudo systemctl enable chatbot-backend
sudo systemctl start chatbot-backend

# Setup frontend
cd ../frontend
npm install
npm run build

# Configure Nginx
sudo tee /etc/nginx/sites-available/chatbot > /dev/null <<EOF
server {
    listen 80;
    server_name your-domain.com;

    # Frontend
    location / {
        root /path/to/frontend/dist;
        try_files \$uri \$uri/ /index.html;
    }

    # Backend API
    location /api/ {
        proxy_pass http://localhost:8000/;
        proxy_http_version 1.1;
        proxy_set_header Upgrade \$http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host \$host;
        proxy_cache_bypass \$http_upgrade;
    }
}
EOF

# Enable site
sudo ln -s /etc/nginx/sites-available/chatbot /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx

# Setup SSL with Let's Encrypt
sudo apt install -y certbot python3-certbot-nginx
sudo certbot --nginx -d your-domain.com
```

### Option 3: Kubernetes Deployment

**k8s/deployment.yaml**:
```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: chatbot-backend
spec:
  replicas: 3
  selector:
    matchLabels:
      app: chatbot-backend
  template:
    metadata:
      labels:
        app: chatbot-backend
    spec:
      containers:
      - name: backend
        image: your-registry/chatbot-backend:latest
        ports:
        - containerPort: 8000
        env:
        - name: OLLAMA_BASE_URL
          value: "http://ollama-service:11434"
        resources:
          requests:
            memory: "2Gi"
            cpu: "1000m"
          limits:
            memory: "4Gi"
            cpu: "2000m"
---
apiVersion: v1
kind: Service
metadata:
  name: chatbot-backend-service
spec:
  selector:
    app: chatbot-backend
  ports:
  - port: 8000
    targetPort: 8000
  type: LoadBalancer
```

## Performance Optimization

### 1. Model Optimization

```bash
# Use quantized models for faster inference
ollama pull llama3.2:7b-q4_0  # 4-bit quantization
ollama pull llama3.2:7b-q8_0  # 8-bit quantization
```

### 2. Backend Optimization

**Use Gunicorn with Uvicorn workers**:

```bash
pip install gunicorn

gunicorn main:app \
  --workers 4 \
  --worker-class uvicorn.workers.UvicornWorker \
  --bind 0.0.0.0:8000 \
  --timeout 120 \
  --graceful-timeout 30
```

**Add caching**:

```python
from functools import lru_cache

@lru_cache(maxsize=100)
def get_cached_response(query: str):
    # Cache common queries
    pass
```

### 3. Database Optimization

**Persistent ChromaDB with better performance**:

```python
import chromadb
from chromadb.config import Settings

client = chromadb.Client(Settings(
    chroma_db_impl="duckdb+parquet",
    persist_directory="./chroma_db",
    anonymized_telemetry=False
))
```

### 4. Load Balancing

**Nginx load balancer config**:

```nginx
upstream backend {
    least_conn;
    server backend1:8000;
    server backend2:8000;
    server backend3:8000;
}

server {
    location /api/ {
        proxy_pass http://backend/;
    }
}
```

## Monitoring

### 1. Health Checks

```python
# Add to main.py
from prometheus_client import Counter, Histogram
import time

REQUEST_COUNT = Counter('request_count', 'App Request Count')
REQUEST_LATENCY = Histogram('request_latency_seconds', 'Request latency')

@app.middleware("http")
async def add_metrics(request, call_next):
    start_time = time.time()
    response = await call_next(request)
    REQUEST_COUNT.inc()
    REQUEST_LATENCY.observe(time.time() - start_time)
    return response
```

### 2. Logging

```python
import logging
from logging.handlers import RotatingFileHandler

handler = RotatingFileHandler(
    'chatbot.log',
    maxBytes=10000000,
    backupCount=5
)

logging.basicConfig(
    handlers=[handler],
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
```

### 3. Monitoring Stack

**docker-compose.monitoring.yml**:

```yaml
version: '3.8'

services:
  prometheus:
    image: prom/prometheus
    ports:
      - "9090:9090"
    volumes:
      - ./prometheus.yml:/etc/prometheus/prometheus.yml

  grafana:
    image: grafana/grafana
    ports:
      - "3001:3000"
    environment:
      - GF_SECURITY_ADMIN_PASSWORD=admin
```

## Security

### 1. API Rate Limiting

```python
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

@app.post("/chat")
@limiter.limit("10/minute")
async def chat(request: Request, message: ChatMessage):
    ...
```

### 2. HTTPS/SSL

```bash
# Let's Encrypt
sudo certbot --nginx -d yourdomain.com

# Or use Cloudflare for SSL termination
```

### 3. Environment Variables

```bash
# Never commit .env files
# Use secrets management
export OLLAMA_API_KEY="your-secret-key"
```

### 4. Firewall Rules

```bash
# Allow only necessary ports
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp
sudo ufw allow 22/tcp
sudo ufw enable
```

## Backup & Recovery

### 1. Backup ChromaDB

```bash
# Backup vector store
tar -czf chroma_backup_$(date +%Y%m%d).tar.gz backend/chroma_db/

# Upload to S3
aws s3 cp chroma_backup_*.tar.gz s3://your-bucket/backups/
```

### 2. Backup Configuration

```bash
# Backup all config files
tar -czf config_backup_$(date +%Y%m%d).tar.gz \
  backend/.env \
  frontend/.env \
  docker-compose.yml
```

## Scaling Strategies

### Horizontal Scaling

1. **Multiple Backend Instances**
   - Load balancer distributes requests
   - Shared ChromaDB or replicated stores
   - Session affinity for conversations

2. **Ollama Cluster**
   - Multiple Ollama instances
   - Round-robin or least-loaded routing
   - Model caching

### Vertical Scaling

1. **Upgrade Instance**
   - More CPU cores
   - More RAM (32GB+)
   - Add GPU for faster inference

2. **Optimize Model**
   - Use smaller model (3B instead of 7B)
   - Quantization (4-bit, 8-bit)
   - Batch processing

## Cost Optimization

### Cloud Costs

**AWS Example** (us-east-1):
- EC2 t3.2xlarge (8 vCPU, 32GB RAM): ~$300/month
- With GPU (g4dn.xlarge): ~$500/month
- Storage (100GB EBS): ~$10/month
- **Total**: ~$310-510/month

**Cost Reduction**:
- Use spot instances (70% savings)
- Auto-scaling during off-peak
- Reserved instances (40% savings)

### Self-Hosted

**Hardware Costs** (one-time):
- Server with 32GB RAM: ~$1,500
- NVIDIA GPU (optional): ~$500-1,000
- **Total**: ~$1,500-2,500

**Operating Costs**:
- Electricity: ~$20-50/month
- Internet: ~$50-100/month
- **Total**: ~$70-150/month

## Troubleshooting Production Issues

### High Memory Usage

```bash
# Check memory
free -h

# Restart services
docker-compose restart backend

# Use smaller model
ollama pull llama3.2:3b
```

### Slow Response Times

```bash
# Check CPU usage
top

# Enable GPU
docker-compose --profile gpu up

# Add more workers
# Update docker-compose.yml: --workers 8
```

### Database Corruption

```bash
# Backup current
mv chroma_db chroma_db.backup

# Rebuild
python main.py  # Will recreate automatically
```

## Maintenance

### Regular Tasks

**Daily**:
- Check logs for errors
- Monitor resource usage
- Verify health endpoints

**Weekly**:
- Review conversation analytics
- Update business knowledge
- Backup databases

**Monthly**:
- Update dependencies
- Security patches
- Performance tuning

### Update Procedure

```bash
# 1. Backup
./backup.sh

# 2. Pull updates
git pull origin main

# 3. Update dependencies
cd backend && pip install -r requirements.txt
cd frontend && npm install

# 4. Rebuild
docker-compose build

# 5. Deploy
docker-compose up -d

# 6. Verify
curl http://localhost:8000/health
```

## Production Checklist

- [ ] SSL/HTTPS configured
- [ ] Rate limiting enabled
- [ ] Monitoring setup (Prometheus/Grafana)
- [ ] Logging configured
- [ ] Backups automated
- [ ] Health checks working
- [ ] Load balancer configured
- [ ] Firewall rules set
- [ ] Environment variables secured
- [ ] Documentation updated
- [ ] Disaster recovery plan
- [ ] Performance tested

## Support

For production issues:
1. Check logs: `docker-compose logs -f`
2. Verify health: `curl http://localhost:8000/health`
3. Review monitoring dashboards
4. Check resource usage: `docker stats`

---

**Deployment Time**: 1-2 hours
**Maintenance**: 2-4 hours/month
**Uptime Target**: 99.9%
