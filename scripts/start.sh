#!/bin/bash

# Start script for Metro Ticket System
# Usage: ./scripts/start.sh

set -e

echo "Starting Metro Ticket System..."
echo ""

# Check if .env exists
if [ ! -f .env ]; then
    echo "Error: .env file not found!"
    echo "Please copy env.example to .env and configure it."
    exit 1
fi

# Start services
docker-compose up -d

# Wait for services to be ready
echo ""
echo "Waiting for services to start..."
sleep 5

# Check health
echo ""
echo "Checking service health..."
./scripts/health_check.sh

echo ""
echo "Services started successfully!"
echo ""
echo "Access the application at:"
echo "  - Local: http://localhost"
echo "  - Direct: http://localhost:8000"
echo ""

