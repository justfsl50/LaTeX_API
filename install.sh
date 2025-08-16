#!/bin/bash

# 🚀 LaTeX API - One-Command Installer for VPS
# Usage: curl -fsSL https://raw.githubusercontent.com/yourrepo/latex-api/main/linux-vps/install.sh | bash

set -e

REPO_URL="https://github.com/yourusername/latex-api"
INSTALL_DIR="$HOME/latex-api"

echo "🚀 LaTeX API VPS Installer"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

# Check if git is installed
if ! command -v git &> /dev/null; then
    echo "📦 Installing git..."
    if command -v apt-get &> /dev/null; then
        sudo apt-get update && sudo apt-get install -y git
    elif command -v yum &> /dev/null; then
        sudo yum install -y git
    else
        echo "❌ Please install git manually"
        exit 1
    fi
fi

# Clone or update repository
if [ -d "$INSTALL_DIR" ]; then
    echo "📂 Updating existing installation..."
    cd "$INSTALL_DIR"
    git pull
else
    echo "📥 Downloading LaTeX API..."
    git clone "$REPO_URL" "$INSTALL_DIR"
    cd "$INSTALL_DIR/linux-vps"
fi

# Make scripts executable
chmod +x *.sh *.py

echo "✅ Installation completed!"
echo ""
echo "🔧 Next steps:"
echo "1. cd $INSTALL_DIR/linux-vps"
echo "2. python3 setup-wizard.py"
echo ""
echo "🚀 Or run auto-setup:"
echo "./auto-setup.sh --domain api.yourdomain.com --email admin@yourdomain.com"
