#!/bin/bash

# Database restore script for Metro Ticket System
# Usage: ./scripts/restore_db.sh <backup_file.sql.gz>

set -e

if [ -z "$1" ]; then
    echo "Usage: $0 <backup_file.sql.gz>"
    echo "Available backups:"
    ls -lh ./backups/*.sql.gz 2>/dev/null || echo "No backups found"
    exit 1
fi

BACKUP_FILE="$1"

if [ ! -f "$BACKUP_FILE" ]; then
    echo "Error: Backup file not found: $BACKUP_FILE"
    exit 1
fi

echo "WARNING: This will replace the current database!"
read -p "Are you sure you want to continue? (yes/no): " confirm

if [ "$confirm" != "yes" ]; then
    echo "Restore cancelled."
    exit 0
fi

echo "Restoring database from: $BACKUP_FILE"

# Decompress if needed
if [[ "$BACKUP_FILE" == *.gz ]]; then
    echo "Decompressing backup..."
    TEMP_FILE="${BACKUP_FILE%.gz}"
    gunzip -c "$BACKUP_FILE" > "$TEMP_FILE"
    BACKUP_FILE="$TEMP_FILE"
    CLEANUP_TEMP=1
else
    CLEANUP_TEMP=0
fi

# Restore database
echo "Restoring database..."
docker-compose exec -T db psql -U postgres -d metro_ticket_db < "$BACKUP_FILE"

# Cleanup temp file
if [ $CLEANUP_TEMP -eq 1 ]; then
    rm "$TEMP_FILE"
fi

echo "Database restore completed successfully!"

