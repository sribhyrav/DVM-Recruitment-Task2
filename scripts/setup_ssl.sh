#!/bin/bash

# SSL setup script with Let's Encrypt
# Usage: ./scripts/setup_ssl.sh <domain> <email>

set -e

if [ -z "$1" ] || [ -z "$2" ]; then
    echo "Usage: $0 <domain> <email>"
    echo "Example: $0 yourdomain.com admin@yourdomain.com"
    exit 1
fi

DOMAIN="$1"
EMAIL="$2"

echo "Setting up SSL certificate for: $DOMAIN"
echo "Email: $EMAIL"
echo ""

# Stop Nginx temporarily
echo "Stopping Nginx container..."
docker-compose stop nginx

# Obtain certificate
echo "Obtaining SSL certificate from Let's Encrypt..."
certbot certonly --standalone -d "$DOMAIN" -d "www.$DOMAIN" --email "$EMAIL" --agree-tos --non-interactive

# Update Nginx configuration
echo "Updating Nginx configuration..."
sed -i "s/YOUR_DOMAIN/$DOMAIN/g" nginx/conf.d/default.conf

# Update docker-compose.yml to mount certificates
echo "Updating docker-compose.yml to mount SSL certificates..."
# This would need manual editing or a more sophisticated script
echo "Please manually update docker-compose.yml to mount /etc/letsencrypt:/etc/letsencrypt:ro in nginx service"
echo ""

# Restart Nginx
echo "Starting Nginx container..."
docker-compose start nginx

echo ""
echo "SSL setup completed!"
echo "Certificate location: /etc/letsencrypt/live/$DOMAIN/"

