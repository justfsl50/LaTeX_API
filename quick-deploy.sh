#!/bin/bash

# 🚀 LaTeX API - One-Command Quick Deploy
# Simplified deployment script with minimal prompts

set -e

# Default configuration
DOMAIN="${1:-api.example.com}"
EMAIL="${2:-admin@example.com}"
API_KEY="${3:-$(openssl rand -base64 32 | tr -d "=+/" | cut -c1-25)}"
SETUP_SSL="${4:-true}"
WORKERS="${5:-4}"

# Colors
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

log() { echo -e "${BLUE}[$(date +'%H:%M:%S')]${NC} $1"; }
success() { echo -e "${GREEN}[SUCCESS]${NC} $1"; }
warning() { echo -e "${YELLOW}[WARNING]${NC} $1"; }
error() { echo -e "${RED}[ERROR]${NC} $1"; }

if [ "$1" = "--help" ] || [ "$1" = "-h" ]; then
    echo "🚀 LaTeX API Quick Deploy"
    echo ""
    echo "Usage: $0 [domain] [email] [api_key] [setup_ssl] [workers]"
    echo ""
    echo "Examples:"
    echo "  $0                                          # Interactive mode"
    echo "  $0 api.yourdomain.com admin@yourdomain.com # Auto-generate API key"
    echo "  $0 api.example.com admin@example.com mykey123 false 8"
    echo ""
    echo "Parameters:"
    echo "  domain     - Your domain name (default: api.example.com)"
    echo "  email      - Email for SSL certificates (default: admin@example.com)"
    echo "  api_key    - API key (default: auto-generated)"
    echo "  setup_ssl  - Setup SSL certificates (default: true)"
    echo "  workers    - Number of API workers (default: 4)"
    exit 0
fi

echo "🚀 LaTeX API Quick Deploy Starting..."
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

# Quick system check
log "Checking system requirements..."
if ! command -v docker &> /dev/null; then
    error "Docker not found. Installing..."
    curl -fsSL https://get.docker.com | sh
    sudo systemctl start docker
    sudo systemctl enable docker
    sudo usermod -a -G docker $USER
    success "Docker installed"
fi

if ! command -v docker-compose &> /dev/null; then
    log "Installing Docker Compose..."
    sudo curl -L "https://github.com/docker/compose/releases/download/v2.21.0/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
    sudo chmod +x /usr/local/bin/docker-compose
    success "Docker Compose installed"
fi

# Generate environment file
log "Creating configuration..."
cat > .env << EOF
API_KEY=$API_KEY
DOMAIN=$DOMAIN
EMAIL=$EMAIL
WORKERS=$WORKERS
MAX_FILE_SIZE_MB=10
MAX_COMPILE_TIME_SECONDS=30
ALLOWED_ORIGINS=https://$DOMAIN
MAX_REQUESTS_PER_MINUTE=60
LOG_LEVEL=INFO
EOF

# Quick SSL setup if requested
if [ "$SETUP_SSL" = "true" ]; then
    log "Setting up SSL certificates..."
    if command -v certbot &> /dev/null || { apt-get update && apt-get install -y certbot; }; then
        sudo certbot certonly --standalone --non-interactive --agree-tos --email $EMAIL -d $DOMAIN || {
            warning "SSL setup failed, continuing with HTTP only"
            SETUP_SSL=false
        }
    else
        warning "Could not install certbot, continuing with HTTP only"
        SETUP_SSL=false
    fi
fi

# Generate optimized Nginx config
log "Generating Nginx configuration..."
if [ "$SETUP_SSL" = "true" ]; then
    cat > nginx.conf << EOF
events { worker_connections 1024; }
http {
    upstream latex_api { server latex-api:8080; }
    limit_req_zone \$binary_remote_addr zone=api:10m rate=60r/m;
    
    server {
        listen 80;
        server_name $DOMAIN;
        return 301 https://\$server_name\$request_uri;
    }
    
    server {
        listen 443 ssl http2;
        server_name $DOMAIN;
        ssl_certificate /etc/letsencrypt/live/$DOMAIN/fullchain.pem;
        ssl_certificate_key /etc/letsencrypt/live/$DOMAIN/privkey.pem;
        ssl_protocols TLSv1.2 TLSv1.3;
        client_max_body_size 10M;
        
        location / {
            limit_req zone=api burst=20 nodelay;
            proxy_pass http://latex_api;
            proxy_set_header Host \$host;
            proxy_set_header X-Real-IP \$remote_addr;
            proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto \$scheme;
        }
        
        location /health {
            proxy_pass http://latex_api;
            access_log off;
        }
    }
}
EOF
else
    cat > nginx.conf << EOF
events { worker_connections 1024; }
http {
    upstream latex_api { server latex-api:8080; }
    limit_req_zone \$binary_remote_addr zone=api:10m rate=60r/m;
    
    server {
        listen 80;
        server_name $DOMAIN;
        client_max_body_size 10M;
        
        location / {
            limit_req zone=api burst=20 nodelay;
            proxy_pass http://latex_api;
            proxy_set_header Host \$host;
            proxy_set_header X-Real-IP \$remote_addr;
            proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        }
        
        location /health {
            proxy_pass http://latex_api;
            access_log off;
        }
    }
}
EOF
fi

# Update Docker Compose for quick deploy
log "Updating Docker Compose..."
SSL_VOLUMES=""
if [ "$SETUP_SSL" = "true" ]; then
    SSL_VOLUMES="      - /etc/letsencrypt:/etc/letsencrypt:ro"
fi

cat > docker-compose.yml << EOF
version: '3.8'
services:
  latex-api:
    build: .
    container_name: latex-api
    restart: unless-stopped
    environment:
      - API_KEY=\${API_KEY}
      - MAX_FILE_SIZE_MB=\${MAX_FILE_SIZE_MB:-10}
    volumes:
      - latex_temp:/tmp/latex_work
    command: ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8080", "--workers", "$WORKERS"]

  nginx:
    image: nginx:alpine
    container_name: latex-nginx
    restart: unless-stopped
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf:ro
$SSL_VOLUMES
    depends_on:
      - latex-api

volumes:
  latex_temp:
EOF

# Quick firewall setup
log "Configuring firewall..."
if command -v ufw &> /dev/null; then
    sudo ufw allow 80/tcp && sudo ufw allow 443/tcp && sudo ufw --force enable
elif command -v firewall-cmd &> /dev/null; then
    sudo firewall-cmd --permanent --add-port=80/tcp --add-port=443/tcp && sudo firewall-cmd --reload
fi

# Deploy
log "Building and starting services..."
docker-compose down --remove-orphans 2>/dev/null || true
docker-compose build --no-cache
docker-compose up -d

# Wait for health check
log "Waiting for services to be ready..."
for i in {1..30}; do
    if curl -sf http://localhost:8080/health >/dev/null 2>&1; then
        success "Services are ready!"
        break
    fi
    sleep 2
done

# Final summary
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
success "🎉 LaTeX API deployed successfully!"
echo ""
if [ "$SETUP_SSL" = "true" ]; then
    echo "🌐 API URL: https://$DOMAIN"
    echo "📚 Docs: https://$DOMAIN/docs"
else
    echo "🌐 API URL: http://$DOMAIN"
    echo "📚 Docs: http://$DOMAIN/docs"
fi
echo "🔑 API Key: $API_KEY"
echo ""
echo "📋 Test command:"
if [ "$SETUP_SSL" = "true" ]; then
    echo "curl -X POST \"https://$DOMAIN/compile/\" -H \"Authorization: Bearer $API_KEY\" -F \"file=@sample.tex\" -o result.pdf"
else
    echo "curl -X POST \"http://$DOMAIN/compile/\" -H \"Authorization: Bearer $API_KEY\" -F \"file=@sample.tex\" -o result.pdf"
fi
echo ""
echo "🔧 Management: docker-compose logs -f"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
