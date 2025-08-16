#!/bin/bash

# 🚀 LaTeX API - Fully Automated Production Setup
# This script automatically sets up HTTPS, SSL, domain configuration, and API generation

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
PURPLE='\033[0;35m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

# Logging functions
log_info() { echo -e "${BLUE}[INFO]${NC} $1"; }
log_success() { echo -e "${GREEN}[SUCCESS]${NC} $1"; }
log_warning() { echo -e "${YELLOW}[WARNING]${NC} $1"; }
log_error() { echo -e "${RED}[ERROR]${NC} $1"; }
log_step() { echo -e "${PURPLE}[STEP]${NC} $1"; }

# Configuration variables
DOMAIN=""
EMAIL=""
API_KEY=""
SETUP_SSL=true
SETUP_FIREWALL=true
WORKERS=4
MAX_FILE_SIZE=10

# Functions
show_banner() {
    echo -e "${CYAN}"
    cat << "EOF"
╔═══════════════════════════════════════════════════════════════╗
║                    LaTeX API Auto Setup                      ║
║           🚀 Production-Ready HTTPS Deployment 🚀            ║
╚═══════════════════════════════════════════════════════════════╝
EOF
    echo -e "${NC}"
}

check_root() {
    if [[ $EUID -eq 0 ]]; then
        log_error "Don't run this script as root! Run as a regular user with sudo access."
        exit 1
    fi
}

check_dependencies() {
    log_step "Checking system dependencies..."
    
    local missing_deps=()
    
    # Check for required commands
    for cmd in curl wget git; do
        if ! command -v $cmd &> /dev/null; then
            missing_deps+=($cmd)
        fi
    done
    
    if [ ${#missing_deps[@]} -gt 0 ]; then
        log_warning "Installing missing dependencies: ${missing_deps[*]}"
        if command -v apt-get &> /dev/null; then
            sudo apt-get update
            sudo apt-get install -y "${missing_deps[@]}"
        elif command -v yum &> /dev/null; then
            sudo yum install -y "${missing_deps[@]}"
        else
            log_error "Unsupported package manager. Please install: ${missing_deps[*]}"
            exit 1
        fi
    fi
    
    log_success "Dependencies check completed"
}

install_docker() {
    if command -v docker &> /dev/null; then
        log_info "Docker already installed"
        return
    fi
    
    log_step "Installing Docker..."
    
    if command -v apt-get &> /dev/null; then
        # Ubuntu/Debian
        curl -fsSL https://get.docker.com -o get-docker.sh
        sudo sh get-docker.sh
        rm get-docker.sh
    elif command -v yum &> /dev/null; then
        # CentOS/RHEL/Oracle Linux
        sudo yum install -y docker
    else
        log_error "Unsupported OS for automatic Docker installation"
        exit 1
    fi
    
    sudo systemctl start docker
    sudo systemctl enable docker
    sudo usermod -a -G docker $USER
    
    log_success "Docker installed successfully"
}

install_docker_compose() {
    if command -v docker-compose &> /dev/null; then
        log_info "Docker Compose already installed"
        return
    fi
    
    log_step "Installing Docker Compose..."
    
    local version="v2.21.0"
    sudo curl -L "https://github.com/docker/compose/releases/download/${version}/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
    sudo chmod +x /usr/local/bin/docker-compose
    
    log_success "Docker Compose installed successfully"
}

generate_api_key() {
    if [ -z "$API_KEY" ]; then
        log_step "Generating secure API key..."
        API_KEY=$(openssl rand -base64 32 | tr -d "=+/" | cut -c1-25)
        log_success "API key generated: $API_KEY"
    fi
}

get_user_input() {
    show_banner
    
    echo -e "${CYAN}Welcome to the LaTeX API Auto Setup!${NC}"
    echo "This script will automatically configure everything for production deployment."
    echo ""
    
    # Domain configuration
    while [ -z "$DOMAIN" ]; do
        read -p "🌐 Enter your domain name (e.g., api.yourdomain.com): " DOMAIN
        if [[ ! "$DOMAIN" =~ ^[a-zA-Z0-9][a-zA-Z0-9-]*[a-zA-Z0-9]*\.[a-zA-Z]{2,}$ ]]; then
            log_error "Invalid domain format. Please enter a valid domain."
            DOMAIN=""
        fi
    done
    
    # Email for SSL certificates
    while [ -z "$EMAIL" ]; do
        read -p "📧 Enter your email for SSL certificates: " EMAIL
        if [[ ! "$EMAIL" =~ ^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$ ]]; then
            log_error "Invalid email format."
            EMAIL=""
        fi
    done
    
    # API Key (optional - will generate if not provided)
    read -p "🔑 Enter API key (leave empty to auto-generate): " API_KEY
    
    # SSL Setup
    read -p "🔒 Set up SSL certificates automatically? (Y/n): " setup_ssl_input
    if [[ "$setup_ssl_input" =~ ^[Nn]$ ]]; then
        SETUP_SSL=false
    fi
    
    # Firewall Setup
    read -p "🔥 Configure firewall automatically? (Y/n): " setup_firewall_input
    if [[ "$setup_firewall_input" =~ ^[Nn]$ ]]; then
        SETUP_FIREWALL=false
    fi
    
    # Performance settings
    read -p "⚡ Number of API workers (default: 4): " workers_input
    WORKERS=${workers_input:-4}
    
    read -p "📦 Max file size in MB (default: 10): " filesize_input
    MAX_FILE_SIZE=${filesize_input:-10}
    
    log_info "Configuration completed"
}

check_domain_dns() {
    log_step "Checking DNS configuration for $DOMAIN..."
    
    local server_ip=$(curl -s https://ifconfig.me || curl -s https://ipecho.net/plain)
    local domain_ip=$(dig +short $DOMAIN | tail -n1)
    
    if [ "$server_ip" != "$domain_ip" ]; then
        log_warning "DNS mismatch detected:"
        log_warning "Server IP: $server_ip"
        log_warning "Domain IP: $domain_ip"
        log_warning "Please update your DNS A record to point $DOMAIN to $server_ip"
        
        read -p "Continue anyway? DNS can be configured later (y/N): " continue_dns
        if [[ ! "$continue_dns" =~ ^[Yy]$ ]]; then
            log_error "Setup cancelled. Please configure DNS first."
            exit 1
        fi
    else
        log_success "DNS configuration verified"
    fi
}

setup_firewall() {
    if [ "$SETUP_FIREWALL" != true ]; then
        return
    fi
    
    log_step "Configuring firewall..."
    
    if command -v ufw &> /dev/null; then
        # Ubuntu/Debian UFW
        sudo ufw allow 22/tcp
        sudo ufw allow 80/tcp
        sudo ufw allow 443/tcp
        sudo ufw --force enable
        log_success "UFW firewall configured"
    elif command -v firewall-cmd &> /dev/null; then
        # CentOS/RHEL/Oracle Linux
        sudo firewall-cmd --permanent --add-port=22/tcp
        sudo firewall-cmd --permanent --add-port=80/tcp
        sudo firewall-cmd --permanent --add-port=443/tcp
        sudo firewall-cmd --reload
        log_success "Firewalld configured"
    elif command -v iptables &> /dev/null; then
        # Generic iptables
        sudo iptables -I INPUT -p tcp --dport 22 -j ACCEPT
        sudo iptables -I INPUT -p tcp --dport 80 -j ACCEPT
        sudo iptables -I INPUT -p tcp --dport 443 -j ACCEPT
        
        # Save iptables rules
        if [ -d /etc/iptables ]; then
            sudo iptables-save | sudo tee /etc/iptables/rules.v4 > /dev/null
        fi
        log_success "Iptables configured"
    else
        log_warning "No supported firewall found. Please configure manually:"
        log_warning "Allow ports: 22 (SSH), 80 (HTTP), 443 (HTTPS)"
    fi
}

generate_environment() {
    log_step "Generating environment configuration..."
    
    generate_api_key
    
    cat > .env << EOF
# LaTeX API Configuration - Generated $(date)

# Security
API_KEY=$API_KEY

# Domain Configuration
DOMAIN=$DOMAIN
EMAIL=$EMAIL

# Performance Settings
WORKERS=$WORKERS
MAX_FILE_SIZE_MB=$MAX_FILE_SIZE
MAX_COMPILE_TIME_SECONDS=30

# CORS Settings
ALLOWED_ORIGINS=https://$DOMAIN

# Rate Limiting
MAX_REQUESTS_PER_MINUTE=60

# Logging
LOG_LEVEL=INFO

# SSL Configuration
SSL_CERT_PATH=/etc/letsencrypt/live/$DOMAIN/fullchain.pem
SSL_KEY_PATH=/etc/letsencrypt/live/$DOMAIN/privkey.pem
EOF
    
    log_success "Environment configuration created"
}

setup_ssl_certificates() {
    if [ "$SETUP_SSL" != true ]; then
        log_warning "SSL setup skipped. HTTPS will not be available."
        return
    fi
    
    log_step "Setting up SSL certificates with Let's Encrypt..."
    
    # Install certbot
    if ! command -v certbot &> /dev/null; then
        if command -v apt-get &> /dev/null; then
            sudo apt-get update
            sudo apt-get install -y certbot
        elif command -v yum &> /dev/null; then
            sudo yum install -y certbot
        else
            log_error "Could not install certbot automatically"
            return 1
        fi
    fi
    
    # Stop any service on port 80
    if sudo netstat -tlnp | grep :80 &> /dev/null; then
        log_info "Stopping services on port 80..."
        sudo pkill -f nginx || true
        sudo docker stop $(sudo docker ps -q --filter "publish=80") 2>/dev/null || true
    fi
    
    # Get certificate
    log_info "Requesting SSL certificate for $DOMAIN..."
    sudo certbot certonly --standalone --non-interactive --agree-tos --email $EMAIL -d $DOMAIN
    
    if [ $? -eq 0 ]; then
        log_success "SSL certificate obtained successfully"
        
        # Set up auto-renewal
        echo "0 12 * * * /usr/bin/certbot renew --quiet" | sudo crontab -
        log_success "SSL auto-renewal configured"
    else
        log_error "SSL certificate generation failed"
        SETUP_SSL=false
    fi
}

generate_nginx_config() {
    log_step "Generating Nginx configuration..."
    
    if [ "$SETUP_SSL" = true ]; then
        # HTTPS configuration
        cat > nginx.conf << EOF
events {
    worker_connections 1024;
}

http {
    upstream latex_api {
        server latex-api:8080;
    }

    # Rate limiting
    limit_req_zone \$binary_remote_addr zone=api:10m rate=60r/m;
    
    # Security headers
    add_header X-Frame-Options DENY;
    add_header X-Content-Type-Options nosniff;
    add_header X-XSS-Protection "1; mode=block";
    add_header Strict-Transport-Security "max-age=31536000; includeSubDomains" always;
    add_header Referrer-Policy "strict-origin-when-cross-origin";

    # HTTP redirect to HTTPS
    server {
        listen 80;
        server_name $DOMAIN;
        return 301 https://\$server_name\$request_uri;
    }

    # HTTPS server
    server {
        listen 443 ssl http2;
        server_name $DOMAIN;

        # SSL configuration
        ssl_certificate /etc/letsencrypt/live/$DOMAIN/fullchain.pem;
        ssl_certificate_key /etc/letsencrypt/live/$DOMAIN/privkey.pem;
        ssl_protocols TLSv1.2 TLSv1.3;
        ssl_ciphers ECDHE-RSA-AES256-GCM-SHA512:DHE-RSA-AES256-GCM-SHA512:ECDHE-RSA-AES256-GCM-SHA384:DHE-RSA-AES256-GCM-SHA384;
        ssl_prefer_server_ciphers off;
        ssl_session_cache shared:SSL:10m;
        ssl_session_timeout 10m;

        # File upload size limit
        client_max_body_size ${MAX_FILE_SIZE}M;

        # Proxy settings
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto \$scheme;

        # API endpoints with rate limiting
        location / {
            limit_req zone=api burst=20 nodelay;
            proxy_pass http://latex_api;
            proxy_timeout 60s;
            proxy_read_timeout 60s;
            proxy_connect_timeout 60s;
            proxy_send_timeout 60s;
        }

        # Health check (no rate limiting)
        location /health {
            proxy_pass http://latex_api;
            access_log off;
        }

        # API documentation
        location /docs {
            proxy_pass http://latex_api;
        }

        location /redoc {
            proxy_pass http://latex_api;
        }
    }
}
EOF
    else
        # HTTP only configuration
        cat > nginx.conf << EOF
events {
    worker_connections 1024;
}

http {
    upstream latex_api {
        server latex-api:8080;
    }

    # Rate limiting
    limit_req_zone \$binary_remote_addr zone=api:10m rate=60r/m;
    
    # Security headers
    add_header X-Frame-Options DENY;
    add_header X-Content-Type-Options nosniff;
    add_header X-XSS-Protection "1; mode=block";

    server {
        listen 80;
        server_name $DOMAIN;

        # File upload size limit
        client_max_body_size ${MAX_FILE_SIZE}M;

        # Proxy settings
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto \$scheme;

        # API endpoints with rate limiting
        location / {
            limit_req zone=api burst=20 nodelay;
            proxy_pass http://latex_api;
            proxy_timeout 60s;
        }

        # Health check (no rate limiting)
        location /health {
            proxy_pass http://latex_api;
            access_log off;
        }

        # API documentation
        location /docs {
            proxy_pass http://latex_api;
        }
    }
}
EOF
    fi
    
    log_success "Nginx configuration generated"
}

update_docker_compose() {
    log_step "Updating Docker Compose configuration..."
    
    # Create SSL volume mount if SSL is enabled
    local ssl_volumes=""
    if [ "$SETUP_SSL" = true ]; then
        ssl_volumes="      - /etc/letsencrypt:/etc/letsencrypt:ro"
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
      - MAX_REQUESTS_PER_MINUTE=\${MAX_REQUESTS_PER_MINUTE:-60}
      - ALLOWED_ORIGINS=\${ALLOWED_ORIGINS:-*}
      - MAX_FILE_SIZE_MB=\${MAX_FILE_SIZE_MB:-10}
    volumes:
      - latex_temp:/tmp/latex_work
    healthcheck:
      test: ["CMD", "python", "-c", "import requests; requests.get('http://localhost:8080/health')"]
      interval: 30s
      timeout: 10s
      retries: 3
      start_period: 40s
    deploy:
      resources:
        limits:
          cpus: '2.0'
          memory: 2G
        reservations:
          cpus: '0.5'
          memory: 512M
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
$ssl_volumes
    depends_on:
      - latex-api
    healthcheck:
      test: ["CMD", "wget", "--quiet", "--tries=1", "--spider", "http://localhost/health"]
      interval: 30s
      timeout: 10s
      retries: 3

volumes:
  latex_temp:
    driver: local
EOF
    
    log_success "Docker Compose configuration updated"
}

deploy_application() {
    log_step "Building and deploying application..."
    
    # Build and start services
    docker-compose down --remove-orphans || true
    docker-compose build --no-cache
    docker-compose up -d
    
    log_info "Waiting for services to start..."
    sleep 15
    
    # Check if services are healthy
    local max_retries=30
    local retry=0
    
    while [ $retry -lt $max_retries ]; do
        if curl -f http://localhost:8080/health &> /dev/null; then
            log_success "Application deployed successfully!"
            break
        fi
        
        retry=$((retry + 1))
        log_info "Waiting for application to be ready... ($retry/$max_retries)"
        sleep 5
    done
    
    if [ $retry -eq $max_retries ]; then
        log_error "Application failed to start properly"
        log_info "Checking logs..."
        docker-compose logs latex-api
        return 1
    fi
}

setup_monitoring() {
    log_step "Setting up monitoring and maintenance..."
    
    # Create monitoring script
    cat > monitor.sh << 'EOF'
#!/bin/bash

# LaTeX API Health Monitor
while true; do
    if ! curl -f http://localhost:8080/health &> /dev/null; then
        echo "$(date): API health check failed, restarting..." >> /var/log/latex-api-monitor.log
        docker-compose restart latex-api
    fi
    sleep 300  # Check every 5 minutes
done
EOF
    
    chmod +x monitor.sh
    
    # Create systemd service for monitoring
    sudo tee /etc/systemd/system/latex-api-monitor.service > /dev/null << EOF
[Unit]
Description=LaTeX API Health Monitor
After=docker.service
Requires=docker.service

[Service]
Type=simple
User=$USER
WorkingDirectory=$(pwd)
ExecStart=$(pwd)/monitor.sh
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF
    
    sudo systemctl daemon-reload
    sudo systemctl enable latex-api-monitor.service
    sudo systemctl start latex-api-monitor.service
    
    log_success "Health monitoring configured"
}

show_summary() {
    echo ""
    echo -e "${GREEN}╔═══════════════════════════════════════════════════════════════╗${NC}"
    echo -e "${GREEN}║                    🎉 SETUP COMPLETED! 🎉                    ║${NC}"
    echo -e "${GREEN}╚═══════════════════════════════════════════════════════════════╝${NC}"
    echo ""
    
    log_success "LaTeX API is now running in production mode!"
    echo ""
    
    if [ "$SETUP_SSL" = true ]; then
        echo -e "${CYAN}🌐 Your API is available at:${NC}"
        echo -e "   • HTTPS: ${GREEN}https://$DOMAIN${NC}"
        echo -e "   • Documentation: ${GREEN}https://$DOMAIN/docs${NC}"
        echo -e "   • Health Check: ${GREEN}https://$DOMAIN/health${NC}"
    else
        echo -e "${CYAN}🌐 Your API is available at:${NC}"
        echo -e "   • HTTP: ${GREEN}http://$DOMAIN${NC}"
        echo -e "   • Documentation: ${GREEN}http://$DOMAIN/docs${NC}"
        echo -e "   • Health Check: ${GREEN}http://$DOMAIN/health${NC}"
    fi
    
    echo ""
    echo -e "${CYAN}🔑 API Authentication:${NC}"
    echo -e "   • API Key: ${YELLOW}$API_KEY${NC}"
    echo ""
    
    echo -e "${CYAN}📋 Example Usage:${NC}"
    if [ "$SETUP_SSL" = true ]; then
        echo -e '   curl -X POST "https://'$DOMAIN'/compile/" \'
    else
        echo -e '   curl -X POST "http://'$DOMAIN'/compile/" \'
    fi
    echo -e '     -H "Authorization: Bearer '$API_KEY'" \'
    echo -e '     -F "file=@sample.tex" --output result.pdf'
    echo ""
    
    echo -e "${CYAN}🔧 Management Commands:${NC}"
    echo -e "   • View logs: ${YELLOW}docker-compose logs -f${NC}"
    echo -e "   • Restart: ${YELLOW}docker-compose restart${NC}"
    echo -e "   • Stop: ${YELLOW}docker-compose down${NC}"
    echo -e "   • Update: ${YELLOW}git pull && docker-compose up -d --build${NC}"
    echo -e "   • Backup: ${YELLOW}./backup.sh${NC}"
    echo ""
    
    if [ "$SETUP_SSL" = true ]; then
        echo -e "${CYAN}🔒 SSL Certificate:${NC}"
        echo -e "   • Auto-renewal: ${GREEN}Configured${NC}"
        echo -e "   • Expires: $(sudo openssl x509 -enddate -noout -in /etc/letsencrypt/live/$DOMAIN/cert.pem | cut -d= -f2)"
    fi
    
    echo ""
    echo -e "${CYAN}📊 Performance Settings:${NC}"
    echo -e "   • Workers: ${YELLOW}$WORKERS${NC}"
    echo -e "   • Max File Size: ${YELLOW}${MAX_FILE_SIZE}MB${NC}"
    echo -e "   • Rate Limit: ${YELLOW}60 requests/minute${NC}"
    echo ""
    
    echo -e "${GREEN}✅ Setup completed successfully!${NC}"
    echo -e "${BLUE}📚 For more information, check the README.md file${NC}"
}

# Main execution
main() {
    check_root
    show_banner
    check_dependencies
    get_user_input
    
    log_step "Starting automated setup..."
    
    install_docker
    install_docker_compose
    check_domain_dns
    setup_firewall
    generate_environment
    setup_ssl_certificates
    generate_nginx_config
    update_docker_compose
    deploy_application
    setup_monitoring
    
    show_summary
}

# Run main function
main "$@"
