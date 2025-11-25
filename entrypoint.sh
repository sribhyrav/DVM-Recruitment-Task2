#!/bin/bash

set -e

echo "Waiting for PostgreSQL to be ready..."
# Install netcat if not available
if ! command -v nc &> /dev/null; then
    apt-get update && apt-get install -y netcat-openbsd
fi

while ! nc -z db 5432; do
  sleep 0.1
done

echo "PostgreSQL is ready!"

# Run migrations
echo "Running migrations..."
python manage.py migrate --noinput

# Collect static files
echo "Collecting static files..."
python manage.py collectstatic --noinput --clear

# Create superuser if it doesn't exist (optional, for initial setup)
# Uncomment the following lines if you want to create a superuser automatically
# echo "Creating superuser..."
# python manage.py shell << EOF
# from metro.models import Passenger
# if not Passenger.objects.filter(is_superuser=True).exists():
#     Passenger.objects.create_superuser('admin', 'admin@example.com', 'admin123')
# EOF

# Start Gunicorn
echo "Starting Gunicorn..."
exec gunicorn metro_ticket_system.wsgi:application \
    --bind 0.0.0.0:8000 \
    --config gunicorn_config.py

