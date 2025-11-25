#!/bin/bash

# Setup script for Metro Ticket System
# This script helps set up the application for the first time

set -e

echo "Metro Ticket System - Setup Script"
echo "=================================="
echo ""

# Check if .env exists
if [ ! -f .env ]; then
    echo "Creating .env file from template..."
    cp env.example .env
    echo ".env file created. Please edit it with your settings."
    echo ""
fi

# Generate SECRET_KEY if not set
if grep -q "your-secret-key-here" .env; then
    echo "Generating SECRET_KEY..."
    SECRET_KEY=$(python3 -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())")
    if [[ "$OSTYPE" == "darwin"* ]]; then
        # macOS
        sed -i '' "s/SECRET_KEY=your-secret-key-here/SECRET_KEY=$SECRET_KEY/" .env
    else
        # Linux
        sed -i "s/SECRET_KEY=your-secret-key-here/SECRET_KEY=$SECRET_KEY/" .env
    fi
    echo "SECRET_KEY generated and added to .env"
    echo ""
fi

echo "Setup complete!"
echo ""
echo "Next steps:"
echo "1. Edit .env file with your configuration"
echo "2. Run: docker-compose build"
echo "3. Run: docker-compose up -d"
echo "4. Run: docker-compose exec web python manage.py createsuperuser"
echo "5. Run: docker-compose exec web python manage.py load_initial_data"
echo ""

