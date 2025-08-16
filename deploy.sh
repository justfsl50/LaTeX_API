#!/bin/bash

# Production deployment script for LaTeX API
set -e

echo "🚀 Starting LaTeX API deployment..."

# Check if running as root
if [[ $EUID -eq 0 ]]; then
   echo "❌ Don't run this script as root"
   exit 1
fi

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed. Please install Docker first."
    exit 1
fi

# Check if Docker Compose is installed
if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose is not installed. Please install Docker Compose first."
    exit 1
fi

# Create .env file if it doesn't exist
if [ ! -f .env ]; then
    echo "📝 Creating .env file from template..."
    cp .env.example .env
    echo "⚠️  Please edit .env file with your configuration"
    echo "⚠️  Especially set a strong API_KEY"
    read -p "Press enter to continue after editing .env file..."
fi

# Create SSL directory for certificates
mkdir -p ssl

# Build and start services
echo "🔨 Building Docker images..."
docker-compose build

echo "🌟 Starting services..."
docker-compose up -d

# Wait for services to be healthy
echo "⏳ Waiting for services to be ready..."
sleep 10

# Check health
if curl -f http://localhost:8080/health > /dev/null 2>&1; then
    echo "✅ LaTeX API is running successfully!"
    echo "📡 API available at: http://localhost:8080"
    echo "📚 Documentation at: http://localhost:8080/docs"
    echo "🏥 Health check: http://localhost:8080/health"
else
    echo "❌ Service health check failed"
    echo "📋 Checking logs..."
    docker-compose logs latex-api
    exit 1
fi

# Setup firewall (if needed)
read -p "🔥 Do you want to configure firewall for port 80 and 443? (y/n): " configure_firewall
if [[ $configure_firewall == "y" ]]; then
    sudo ufw allow 80/tcp
    sudo ufw allow 443/tcp
    echo "✅ Firewall configured"
fi

echo ""
echo "🎉 Deployment completed successfully!"
echo ""
echo "📋 Next steps:"
echo "1. Configure your domain to point to this server"
echo "2. Add SSL certificates to ./ssl/ directory"
echo "3. Update nginx.conf with your domain name"
echo "4. Restart nginx: docker-compose restart nginx"
echo ""
echo "🔧 Useful commands:"
echo "  View logs: docker-compose logs -f"
echo "  Stop services: docker-compose down"
echo "  Update: git pull && docker-compose up -d --build"
echo ""
