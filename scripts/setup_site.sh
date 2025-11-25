#!/bin/bash

# Setup Django site for AllAuth
# Usage: ./scripts/setup_site.sh <domain>

set -e

if [ -z "$1" ]; then
    echo "Usage: $0 <domain>"
    echo "Example: $0 yourdomain.com"
    exit 1
fi

DOMAIN="$1"

echo "Setting up Django site for domain: $DOMAIN"
echo ""

docker-compose exec web python manage.py shell << EOF
from django.contrib.sites.models import Site
site = Site.objects.get(id=1)
site.domain = '$DOMAIN'
site.name = 'Metro Ticket System'
site.save()
print(f"Site updated: {site.domain} - {site.name}")
EOF

echo ""
echo "Site setup completed!"

