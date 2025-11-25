#!/bin/bash

# Database backup script for Metro Ticket System
# Usage: ./scripts/backup_db.sh

set -e

BACKUP_DIR="./backups"
TIMESTAMP=$(date +%Y%m%d_%H%M%S)
BACKUP_FILE="$BACKUP_DIR/backup_$TIMESTAMP.sql"

# Create backup directory if it doesn't exist
mkdir -p "$BACKUP_DIR"

echo "Starting database backup..."
echo "Backup file: $BACKUP_FILE"

# Check if running in Docker
if [ -f /.dockerenv ] || [ -n "$DOCKER_CONTAINER" ]; then
    # Running inside Docker container
    docker-compose exec -T db pg_dump -U postgres metro_ticket_db > "$BACKUP_FILE"
else
    # Running on host
    docker-compose exec -T db pg_dump -U postgres metro_ticket_db > "$BACKUP_FILE"
fi

# Compress backup
gzip "$BACKUP_FILE"
BACKUP_FILE="${BACKUP_FILE}.gz"

echo "Backup completed: $BACKUP_FILE"

# Keep only last 30 backups
echo "Cleaning old backups (keeping last 30)..."
ls -t "$BACKUP_DIR"/*.sql.gz 2>/dev/null | tail -n +31 | xargs -r rm

echo "Backup process completed successfully!"

