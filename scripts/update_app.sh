#!/bin/bash

# Application update script for Metro Ticket System
# Usage: ./scripts/update_app.sh

set -e

echo "Metro Ticket System - Update Script"
echo "===================================="
echo ""

# Check if git is available
if ! command -v git &> /dev/null; then
    echo "Git is not installed. Skipping git pull."
    SKIP_GIT=1
else
    SKIP_GIT=0
fi

# Pull latest changes
if [ $SKIP_GIT -eq 0 ]; then
    echo "Pulling latest changes from repository..."
    git pull
    echo ""
fi

# Backup database before update
echo "Creating database backup..."
./scripts/backup_db.sh
echo ""

# Rebuild Docker images
echo "Rebuilding Docker images..."
docker-compose build
echo ""

# Run migrations
echo "Running database migrations..."
docker-compose exec web python manage.py migrate --noinput
echo ""

# Collect static files
echo "Collecting static files..."
docker-compose exec web python manage.py collectstatic --noinput --clear
echo ""

# Restart services
echo "Restarting services..."
docker-compose restart web nginx
echo ""

echo "Update completed successfully!"
echo ""
echo "Checking service status..."
docker-compose ps

