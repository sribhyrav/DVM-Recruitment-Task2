#!/bin/bash

# Cleanup script for Metro Ticket System
# Usage: ./scripts/cleanup.sh [--all]

set -e

CLEAN_ALL=false

if [ "$1" = "--all" ]; then
    CLEAN_ALL=true
fi

echo "Metro Ticket System - Cleanup Script"
echo "===================================="
echo ""

# Stop containers
echo "Stopping containers..."
docker-compose down

if [ "$CLEAN_ALL" = true ]; then
    echo ""
    echo "WARNING: This will remove all containers, volumes, and images!"
    read -p "Are you sure? (yes/no): " confirm
    
    if [ "$confirm" = "yes" ]; then
        # Remove containers
        echo "Removing containers..."
        docker-compose down -v --rmi all
        
        # Remove volumes
        echo "Removing volumes..."
        docker volume prune -f
        
        echo ""
        echo "Complete cleanup finished!"
    else
        echo "Cleanup cancelled."
    fi
else
    echo ""
    echo "Containers stopped. Use --all flag to remove volumes and images."
fi

