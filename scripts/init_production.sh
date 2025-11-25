#!/bin/bash

# Production initialization script
# Usage: ./scripts/init_production.sh

set -e

echo "Metro Ticket System - Production Initialization"
echo "================================================"
echo ""

# Check if .env exists
if [ ! -f .env ]; then
    echo "Creating .env file from template..."
    cp env.example .env
    echo ""
    echo "IMPORTANT: Please edit .env file with your production settings!"
    echo "Press Enter to continue after editing .env..."
    read
fi

# Generate SECRET_KEY if needed
if grep -q "your-secret-key-here" .env; then
    echo "Generating SECRET_KEY..."
    SECRET_KEY=$(python3 -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())")
    if [[ "$OSTYPE" == "darwin"* ]]; then
        sed -i '' "s/SECRET_KEY=your-secret-key-here/SECRET_KEY=$SECRET_KEY/" .env
    else
        sed -i "s/SECRET_KEY=your-secret-key-here/SECRET_KEY=$SECRET_KEY/" .env
    fi
    echo "SECRET_KEY generated"
fi

# Build Docker images
echo ""
echo "Building Docker images..."
docker-compose build

# Start services
echo ""
echo "Starting services..."
docker-compose up -d

# Wait for database
echo ""
echo "Waiting for database to be ready..."
sleep 10

# Run migrations
echo ""
echo "Running database migrations..."
docker-compose exec web python manage.py migrate --noinput

# Collect static files
echo ""
echo "Collecting static files..."
docker-compose exec web python manage.py collectstatic --noinput

# Create backups directory
echo ""
echo "Creating backups directory..."
mkdir -p backups

# Setup Django site
echo ""
read -p "Enter your domain name (e.g., yourdomain.com): " DOMAIN
if [ ! -z "$DOMAIN" ]; then
    ./scripts/setup_site.sh "$DOMAIN"
fi

# Create superuser
echo ""
echo "Creating superuser..."
docker-compose exec web python manage.py createsuperuser || echo "Superuser creation skipped or failed"

# Load initial data
echo ""
read -p "Load initial metro data? (y/n): " LOAD_DATA
if [ "$LOAD_DATA" = "y" ]; then
    ./scripts/load_data.sh
fi

# Health check
echo ""
echo "Running health check..."
./scripts/health_check.sh

echo ""
echo "================================================"
echo "Production initialization completed!"
echo ""
echo "Next steps:"
echo "1. Configure SSL certificate (see DEPLOYMENT.md)"
echo "2. Set up Google OAuth credentials"
echo "3. Configure email settings"
echo "4. Set up automated backups"
echo ""

