# 🚀 LaTeX API - VPS Deployment Guide

## 📦 Quick Upload & Deploy

### Step 1: Upload to VPS
```bash
# From your local machine
scp -r linux-vps user@your-vps-ip:/home/user/latex-api
```

### Step 2: Connect & Deploy
```bash
# SSH to your VPS
ssh user@your-vps-ip

# Navigate to project
cd latex-api

# Make scripts executable
chmod +x *.sh *.py

# Run interactive setup (recommended)
python3 setup-wizard.py
```

## ⚡ Alternative Quick Commands

### One-Line Auto Setup
```bash
./auto-setup.sh --domain api.yourdomain.com --email admin@yourdomain.com
```

### Minimal Setup
```bash
./quick-deploy.sh api.yourdomain.com admin@yourdomain.com
```

### Manual Setup
```bash
# 1. Configure environment
cp env.example .env
nano .env

# 2. Deploy
./deploy.sh
```

## 🔧 Post-Deployment

### Test Your API
```bash
# Health check
curl https://api.yourdomain.com/health

# Test compilation
curl -X POST "https://api.yourdomain.com/compile/" \
  -H "Authorization: Bearer YOUR-API-KEY" \
  -F "file=@sample.tex" \
  --output test.pdf
```

### Generate Client Libraries
```bash
python3 api-generator.py --api-url https://api.yourdomain.com
```

### Monitor Services
```bash
# View logs
docker-compose logs -f

# Check status
docker ps

# Restart if needed
docker-compose restart
```

## 🆘 Troubleshooting

### If Setup Fails
```bash
# Check system requirements
docker --version
docker-compose --version

# Check ports
sudo netstat -tlnp | grep -E ':80|:443'

# Check DNS
dig +short yourdomain.com
```

### Reset & Retry
```bash
# Stop services
docker-compose down

# Clean up
docker system prune -f

# Retry setup
./auto-setup.sh
```

---

**🎉 Your LaTeX API will be live at: `https://api.yourdomain.com`**

**📚 Documentation: `https://api.yourdomain.com/docs`**
