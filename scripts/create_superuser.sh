#!/bin/bash

# Create superuser script
# Usage: ./scripts/create_superuser.sh

set -e

echo "Creating Django superuser..."
echo ""

docker-compose exec web python manage.py createsuperuser

echo ""
echo "Superuser created successfully!"

