# 🚀 LaTeX API - Linux VPS Deployment

**Production-ready LaTeX-to-PDF compiler API** optimized for Linux VPS deployment with automated setup, SSL, and monitoring.

## ✨ Key Features

- 🔒 **Enterprise Security**: Input validation, sandboxing, API authentication
- 🚀 **High Performance**: Multi-worker deployment, async processing  
- 📊 **Full Monitoring**: Health checks, logging, auto-restart
- 🌐 **HTTPS Ready**: Automatic SSL certificates with Let's Encrypt
- 📦 **One-Command Setup**: Complete automation from domain to deployment

## 🚀 Quick Deployment

### Option 1: 🧙‍♂️ Interactive Setup Wizard (Recommended)
```bash
python3 setup-wizard.py
```
*Guides you through domain, SSL, and configuration setup*

### Option 2: ⚡ One-Command Auto Deploy
```bash
# Full automated setup
./auto-setup.sh

# Quick deploy with domain
./quick-deploy.sh api.yourdomain.com admin@yourdomain.com
```

### Option 3: 📦 Traditional Setup
```bash
# Copy environment template
cp env.example .env
# Edit .env with your configuration
nano .env

# Deploy
./deploy.sh
```

## 📋 VPS Requirements

- **OS**: Ubuntu 20.04+, CentOS 8+, or Debian 11+
- **RAM**: 1GB minimum, 2GB recommended
- **Storage**: 5GB free space
- **Network**: Public IP with ports 80/443 access
- **Domain**: Pointing to your VPS IP (for SSL)

## 🔧 Pre-Installation

### Update System
```bash
# Ubuntu/Debian
sudo apt update && sudo apt upgrade -y

# CentOS/RHEL
sudo yum update -y
```

### Install Basic Tools
```bash
# Ubuntu/Debian
sudo apt install -y curl wget git

# CentOS/RHEL  
sudo yum install -y curl wget git
```

## 🌐 Domain Setup

1. **Point your domain** to your VPS IP address
2. **Verify DNS**: `dig +short yourdomain.com`
3. **Should return** your VPS IP address

## 🚀 Deployment Steps

### Step 1: Upload Files
```bash
# Upload this folder to your VPS
scp -r linux-vps user@your-vps-ip:/home/user/
ssh user@your-vps-ip
cd linux-vps
```

### Step 2: Run Setup
```bash
# Interactive wizard (recommended)
python3 setup-wizard.py

# Or automated setup
./auto-setup.sh --domain api.yourdomain.com --email admin@yourdomain.com
```

### Step 3: Verify Deployment
```bash
# Check health
curl https://api.yourdomain.com/health

# Test compilation
curl -X POST "https://api.yourdomain.com/compile/" \
  -H "Authorization: Bearer YOUR-API-KEY" \
  -F "file=@sample.tex" --output test.pdf
```

## 📡 API Endpoints

### POST `/compile/` - Compile LaTeX to PDF
Upload a `.tex` file and receive a compiled PDF.

**Authentication**: Bearer token (if API key is set)

**Example**:
```bash
curl -X POST "https://api.yourdomain.com/compile/" \
  -H "Authorization: Bearer your-api-key" \
  -F "file=@document.tex" \
  --output result.pdf
```

### GET `/health` - Health Check
Returns service status and configuration.

### GET `/docs` - Interactive Documentation
Swagger UI for API testing and exploration.

## 🔒 Security Configuration

### Environment Variables (.env)
```bash
# Required
API_KEY=your-secure-api-key-here
DOMAIN=api.yourdomain.com
EMAIL=admin@yourdomain.com

# Optional
WORKERS=4
MAX_FILE_SIZE_MB=10
MAX_COMPILE_TIME_SECONDS=30
```

### Firewall Setup
```bash
# Ubuntu (UFW)
sudo ufw allow ssh
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp
sudo ufw enable

# CentOS (Firewalld)
sudo firewall-cmd --permanent --add-service=ssh
sudo firewall-cmd --permanent --add-port=80/tcp
sudo firewall-cmd --permanent --add-port=443/tcp
sudo firewall-cmd --reload
```

## 🔧 Management Commands

### View Logs
```bash
docker-compose logs -f          # All services
docker-compose logs -f latex-api  # API only
docker-compose logs -f nginx      # Nginx only
```

### Control Services
```bash
docker-compose restart    # Restart all services
docker-compose stop      # Stop all services
docker-compose down      # Stop and remove containers
docker-compose up -d     # Start services in background
```

### Updates
```bash
# Pull latest changes
git pull

# Rebuild and restart
docker-compose up -d --build
```

### Backup
```bash
./backup.sh
```

## 📊 Monitoring

### Health Checks
```bash
# API health
curl https://api.yourdomain.com/health

# Nginx status
curl -I https://api.yourdomain.com/
```

### Performance Monitoring
```bash
# Container stats
docker stats

# System resources
htop
df -h
```

## 🔧 Troubleshooting

### Common Issues

1. **SSL Certificate Failed**
   ```bash
   # Check DNS
   dig +short yourdomain.com
   
   # Manual certificate
   sudo certbot certonly --standalone -d yourdomain.com
   ```

2. **API Not Responding**
   ```bash
   # Check logs
   docker-compose logs latex-api
   
   # Restart service
   docker-compose restart latex-api
   ```

3. **Compilation Errors**
   ```bash
   # Check LaTeX logs
   docker-compose exec latex-api tail -f /var/log/latex-api.log
   ```

4. **Permission Issues**
   ```bash
   # Fix ownership
   sudo chown -R $USER:$USER .
   
   # Make scripts executable
   chmod +x *.sh
   ```

### Debug Mode
```bash
# Run with verbose logging
LOG_LEVEL=DEBUG docker-compose up -d

# View detailed logs
docker-compose logs -f --tail=100
```

## 📈 Performance Tuning

### Scale Workers
Edit `docker-compose.yml`:
```yaml
command: ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8080", "--workers", "8"]
```

### Resource Limits
```yaml
deploy:
  resources:
    limits:
      cpus: '4.0'
      memory: 4G
    reservations:
      cpus: '1.0'
      memory: 1G
```

### Nginx Optimization
Edit `nginx.conf`:
```nginx
worker_processes auto;
worker_connections 2048;
```

## 📚 Client Libraries

Generate client libraries for your API:
```bash
# Generate all clients
python3 api-generator.py --api-url https://api.yourdomain.com

# Available clients: Python, JavaScript, cURL examples
```

## 🆘 Support

### Get Help
- **API Docs**: `https://api.yourdomain.com/docs`
- **Health Check**: `https://api.yourdomain.com/health`
- **Logs**: `docker-compose logs -f`

### Useful Commands
```bash
# System info
uname -a
docker --version
docker-compose --version

# Service status
systemctl status docker
docker ps

# Disk usage
df -h
du -sh .
```

---

## 🎉 Quick Start Summary

1. **Upload files** to your VPS
2. **Run**: `python3 setup-wizard.py`
3. **Follow prompts** for domain/SSL setup
4. **Test**: `curl https://api.yourdomain.com/health`
5. **Deploy**: Your API is ready! 🚀

**Need help?** Check the logs: `docker-compose logs -f`
