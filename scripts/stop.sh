#!/bin/bash

# Stop script for Metro Ticket System
# Usage: ./scripts/stop.sh

set -e

echo "Stopping Metro Ticket System..."
echo ""

docker-compose down

echo ""
echo "Services stopped successfully!"

