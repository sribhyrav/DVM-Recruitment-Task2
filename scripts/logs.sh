#!/bin/bash

# View logs script
# Usage: ./scripts/logs.sh [service]

set -e

SERVICE="${1:-}"

if [ -z "$SERVICE" ]; then
    echo "Viewing logs for all services..."
    echo "Press Ctrl+C to exit"
    echo ""
    docker-compose logs -f
else
    echo "Viewing logs for service: $SERVICE"
    echo "Press Ctrl+C to exit"
    echo ""
    docker-compose logs -f "$SERVICE"
fi

