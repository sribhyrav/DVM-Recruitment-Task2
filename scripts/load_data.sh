#!/bin/bash

# Load initial data script
# Usage: ./scripts/load_data.sh

set -e

echo "Loading initial metro data..."
echo ""

docker-compose exec web python manage.py load_initial_data

echo ""
echo "Data loading completed!"

