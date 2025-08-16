#!/bin/bash

# Backup script for LaTeX API
set -e

BACKUP_DIR="/opt/backups/latex-api"
DATE=$(date +%Y%m%d_%H%M%S)
BACKUP_FILE="latex-api-backup-$DATE.tar.gz"

echo "📦 Creating backup..."

# Create backup directory
sudo mkdir -p $BACKUP_DIR

# Create backup archive
tar -czf "/tmp/$BACKUP_FILE" \
    --exclude='node_modules' \
    --exclude='.git' \
    --exclude='*.log' \
    --exclude='*.aux' \
    --exclude='*.pdf' \
    .

# Move to backup directory
sudo mv "/tmp/$BACKUP_FILE" "$BACKUP_DIR/"

echo "✅ Backup created: $BACKUP_DIR/$BACKUP_FILE"

# Keep only last 7 days of backups
sudo find $BACKUP_DIR -name "latex-api-backup-*.tar.gz" -mtime +7 -delete

echo "🧹 Old backups cleaned up"
echo "📋 Current backups:"
sudo ls -la $BACKUP_DIR/
