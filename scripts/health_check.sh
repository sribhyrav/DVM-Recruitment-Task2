#!/bin/bash

# Health check script for Metro Ticket System
# Usage: ./scripts/health_check.sh

set -e

echo "Metro Ticket System - Health Check"
echo "==================================="
echo ""

# Check Docker containers
echo "Checking Docker containers..."
if docker-compose ps | grep -q "Up"; then
    echo "✓ All containers are running"
    docker-compose ps
else
    echo "✗ Some containers are not running"
    docker-compose ps
    exit 1
fi
echo ""

# Check database connection
echo "Checking database connection..."
if docker-compose exec -T db pg_isready -U postgres > /dev/null 2>&1; then
    echo "✓ Database is accessible"
else
    echo "✗ Database is not accessible"
    exit 1
fi
echo ""

# Check web service
echo "Checking web service..."
if curl -f http://localhost:8000/ > /dev/null 2>&1; then
    echo "✓ Web service is responding"
else
    echo "✗ Web service is not responding"
    exit 1
fi
echo ""

# Check Nginx
echo "Checking Nginx..."
if docker-compose exec nginx nginx -t > /dev/null 2>&1; then
    echo "✓ Nginx configuration is valid"
else
    echo "✗ Nginx configuration has errors"
    docker-compose exec nginx nginx -t
    exit 1
fi
echo ""

echo "All health checks passed!"

