# Deployment Guide

This guide covers deploying the Agentic Honeypot API to various platforms.

## Table of Contents
1. [Local Development](#local-development)
2. [Docker Deployment](#docker-deployment)
3. [Cloud Platforms](#cloud-platforms)
   - [AWS EC2](#aws-ec2)
   - [Google Cloud Run](#google-cloud-run)
   - [DigitalOcean App Platform](#digitalocean-app-platform)
   - [Heroku](#heroku)
4. [Production Considerations](#production-considerations)

---

## Local Development

### Prerequisites
- Python 3.11 or higher
- pip (Python package manager)
- Git

### Setup Steps

1. **Clone the repository**
```bash
git clone <repository-url>
cd agentic-honeypot
```

2. **Create virtual environment**
```bash
python -m venv venv

# On Windows
venv\Scripts\activate

# On Linux/Mac
source venv/bin/activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Configure environment**
```bash
cp .env.example .env
# Edit .env with your settings
```

5. **Run the server**
```bash
python main.py
```

The API will be available at `http://localhost:8000`

---

## Docker Deployment

### Using Docker Compose (Recommended)

1. **Configure environment**
```bash
cp .env.example .env
# Edit .env with your settings
```

2. **Build and start**
```bash
docker-compose up -d
```

3. **View logs**
```bash
docker-compose logs -f
```

4. **Stop services**
```bash
docker-compose down
```

### Using Docker Directly

1. **Build the image**
```bash
docker build -t agentic-honeypot .
```

2. **Run the container**
```bash
docker run -d \
  -p 8000:8000 \
  -e HONEYPOT_API_KEY=your-secret-api-key \
  -e ANTHROPIC_API_KEY=your-anthropic-key \
  --name honeypot \
  agentic-honeypot
```

3. **Check logs**
```bash
docker logs -f honeypot
```

---

## Cloud Platforms

### AWS EC2

1. **Launch EC2 Instance**
   - Choose Ubuntu 24.04 LTS
   - Instance type: t3.small or larger
   - Configure security group: Allow port 8000

2. **Connect to instance**
```bash
ssh -i your-key.pem ubuntu@your-instance-ip
```

3. **Install Docker**
```bash
sudo apt update
sudo apt install -y docker.io docker-compose
sudo usermod -aG docker $USER
```

4. **Deploy application**
```bash
git clone <repository-url>
cd agentic-honeypot
cp .env.example .env
# Edit .env
sudo docker-compose up -d
```

5. **Configure reverse proxy (optional but recommended)**
```bash
sudo apt install nginx

# Create nginx config
sudo nano /etc/nginx/sites-available/honeypot
```

Add this configuration:
```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

```bash
sudo ln -s /etc/nginx/sites-available/honeypot /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

---

### Google Cloud Run

1. **Prepare for Cloud Run**

Create `cloudbuild.yaml`:
```yaml
steps:
  - name: 'gcr.io/cloud-builders/docker'
    args: ['build', '-t', 'gcr.io/$PROJECT_ID/honeypot', '.']
  - name: 'gcr.io/cloud-builders/docker'
    args: ['push', 'gcr.io/$PROJECT_ID/honeypot']
```

2. **Deploy**
```bash
gcloud builds submit --config cloudbuild.yaml
gcloud run deploy honeypot \
  --image gcr.io/$PROJECT_ID/honeypot \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --set-env-vars HONEYPOT_API_KEY=your-key
```

---

### DigitalOcean App Platform

1. **Create `app.yaml`**
```yaml
name: agentic-honeypot
services:
  - name: api
    github:
      repo: your-username/agentic-honeypot
      branch: main
    build_command: pip install -r requirements.txt
    run_command: uvicorn main:app --host 0.0.0.0 --port 8000
    envs:
      - key: HONEYPOT_API_KEY
        value: your-secret-api-key
        type: SECRET
    http_port: 8000
    instance_count: 1
    instance_size_slug: basic-xxs
```

2. **Deploy via CLI**
```bash
doctl apps create --spec app.yaml
```

Or deploy through the DigitalOcean web interface.

---

### Heroku

1. **Create `Procfile`**
```
web: uvicorn main:app --host 0.0.0.0 --port $PORT
```

2. **Create `runtime.txt`**
```
python-3.11.7
```

3. **Deploy**
```bash
heroku login
heroku create agentic-honeypot
git push heroku main

# Set environment variables
heroku config:set HONEYPOT_API_KEY=your-secret-api-key
heroku config:set ANTHROPIC_API_KEY=your-anthropic-key
```

---

## Production Considerations

### Security

1. **Use strong API keys**
```bash
# Generate a secure API key
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

2. **Enable HTTPS**
   - Use Let's Encrypt for free SSL certificates
   - Configure nginx or use cloud platform SSL

3. **Rate limiting**
   - Add rate limiting middleware
   - Use cloud platform rate limiting features

4. **API key rotation**
   - Implement API key rotation strategy
   - Support multiple valid keys during transition

### Monitoring

1. **Add logging aggregation**
   - Use CloudWatch (AWS)
   - Use Cloud Logging (GCP)
   - Use Papertrail or Loggly

2. **Set up alerts**
   - Monitor API response times
   - Track error rates
   - Alert on high traffic

3. **Application Performance Monitoring**
   - New Relic
   - Datadog
   - Application Insights (Azure)

### Scaling

1. **Horizontal scaling**
   - Use container orchestration (Kubernetes)
   - Enable auto-scaling on cloud platforms
   - Use load balancers

2. **Database for sessions**
   - Replace in-memory sessions with Redis
   - Use managed Redis (ElastiCache, Cloud Memorystore)

3. **Caching**
   - Cache scam detection patterns
   - Cache common responses

### Database Setup (Optional)

For production, replace in-memory storage with Redis:

```python
# Install redis
pip install redis

# In main.py
import redis

# Replace sessions dict with Redis
redis_client = redis.Redis(
    host='localhost',
    port=6379,
    decode_responses=True
)
```

### Environment Variables for Production

```bash
# Required
HONEYPOT_API_KEY=<strong-random-key>

# Optional but recommended
ANTHROPIC_API_KEY=<your-key>
REDIS_URL=redis://localhost:6379
DATABASE_URL=postgresql://user:pass@host/db
LOG_LEVEL=INFO
ENVIRONMENT=production

# Monitoring
SENTRY_DSN=<your-sentry-dsn>
NEW_RELIC_LICENSE_KEY=<your-key>
```

### Health Checks

Configure health check endpoints in your infrastructure:
- **Endpoint**: `/health`
- **Interval**: 30 seconds
- **Timeout**: 10 seconds
- **Unhealthy threshold**: 3 failures

### Backup and Recovery

1. **Session data backup**
   - If using Redis, enable persistence
   - Regular snapshots of session data

2. **Configuration backup**
   - Version control all configuration
   - Document deployment steps

### Load Testing

Before production deployment, perform load testing:

```bash
# Install locust
pip install locust

# Create locustfile.py
# Run load tests
locust -f locustfile.py --host http://localhost:8000
```

---

## Troubleshooting

### Common Issues

1. **Port already in use**
```bash
# Find process using port 8000
lsof -i :8000
# Kill the process
kill -9 <PID>
```

2. **Docker permission denied**
```bash
sudo usermod -aG docker $USER
# Log out and log back in
```

3. **Module import errors**
```bash
# Ensure virtual environment is activated
pip install -r requirements.txt
```

4. **API key authentication fails**
   - Check header format: `x-api-key`
   - Verify API key in .env matches request

---

## Support

For deployment issues:
1. Check logs: `docker-compose logs -f`
2. Verify environment variables: `docker-compose config`
3. Test health endpoint: `curl http://localhost:8000/health`
4. Review application logs for detailed errors

For additional help, open an issue on the repository.
