# Phase 3: Deployment Guide

This guide will help you deploy the Metro Ticket System to DigitalOcean using Docker, Nginx, and Gunicorn.

## Prerequisites

- A DigitalOcean account
- A domain name (from Namecheap, Azure, or any registrar)
- Basic knowledge of Linux commands
- SSH access to your server

## Step 1: Create DigitalOcean Droplet

1. Log in to [DigitalOcean](https://www.digitalocean.com/)
2. Click "Create" → "Droplets"
3. Choose:
   - **Image**: Ubuntu 22.04 LTS
   - **Plan**: Basic plan (at least 2GB RAM recommended)
   - **Region**: Choose closest to your users
   - **Authentication**: SSH keys (recommended) or password
4. Click "Create Droplet"
5. Note your droplet's IP address

## Step 2: Configure Domain

1. Go to your domain registrar (Namecheap, Azure, etc.)
2. Add DNS records:
   - **A Record**: `@` → Your droplet IP
   - **A Record**: `www` → Your droplet IP
3. Wait for DNS propagation (can take up to 48 hours, usually much faster)

## Step 3: Initial Server Setup

### Connect to your server:
```bash
ssh root@your_droplet_ip
```

### Update system:
```bash
apt update && apt upgrade -y
```

### Install Docker and Docker Compose:
```bash
# Install Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sh get-docker.sh

# Install Docker Compose
apt install docker-compose -y

# Add your user to docker group (if not root)
usermod -aG docker $USER
```

### Install additional tools:
```bash
apt install -y git nginx certbot python3-certbot-nginx
```

## Step 4: Clone and Configure Application

### Clone your repository:
```bash
cd /opt
git clone your-repository-url metro-ticket-system
cd metro-ticket-system
```

### Create environment file:
```bash
cp .env.example .env
nano .env
```

### Update `.env` with your settings:
```bash
SECRET_KEY=generate-a-secure-random-key-here
DEBUG=False
ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com

DB_NAME=metro_ticket_db
DB_USER=postgres
DB_PASSWORD=your-secure-database-password

GOOGLE_CLIENT_ID=your-google-client-id
GOOGLE_CLIENT_SECRET=your-google-client-secret

EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-app-password
DEFAULT_FROM_EMAIL=noreply@yourdomain.com
```

### Generate a secure SECRET_KEY:
```bash
python3 -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

## Step 5: Configure Nginx for SSL

### Update Nginx configuration with your domain:
```bash
nano nginx/conf.d/default.conf
```

Replace `YOUR_DOMAIN` with your actual domain name in the SSL certificate paths.

### For initial setup (HTTP only), use:
```bash
# Rename the HTTP-only config
mv nginx/conf.d/default.conf nginx/conf.d/default-https.conf
mv nginx/conf.d/default-http.conf nginx/conf.d/default.conf
```

## Step 6: Build and Start Containers

### Build Docker images:
```bash
docker-compose build
```

### Start services:
```bash
docker-compose up -d
```

### Check logs:
```bash
docker-compose logs -f
```

### Create superuser:
```bash
docker-compose exec web python manage.py createsuperuser
```

### Load initial data:
```bash
docker-compose exec web python manage.py load_initial_data
```

### Set up Django site for AllAuth:
```bash
docker-compose exec web python manage.py shell
```

In the shell:
```python
from django.contrib.sites.models import Site
site = Site.objects.get(id=1)
site.domain = 'yourdomain.com'
site.name = 'Metro Ticket System'
site.save()
exit()
```

## Step 7: Set Up SSL with Let's Encrypt

### Stop Nginx container temporarily:
```bash
docker-compose stop nginx
```

### Obtain SSL certificate:
```bash
certbot certonly --standalone -d yourdomain.com -d www.yourdomain.com
```

### Update Nginx configuration:
```bash
nano nginx/conf.d/default.conf
```

Update the SSL certificate paths to match your domain.

### Create directory for certificates in Nginx container:
Update `docker-compose.yml` to mount Let's Encrypt certificates:

```yaml
nginx:
  volumes:
    - ./nginx/nginx.conf:/etc/nginx/nginx.conf
    - ./nginx/conf.d:/etc/nginx/conf.d
    - static_volume:/app/staticfiles
    - media_volume:/app/media
    - /etc/letsencrypt:/etc/letsencrypt:ro
```

### Restart services:
```bash
docker-compose up -d
```

### Set up auto-renewal:
```bash
crontab -e
```

Add:
```bash
0 0 * * * certbot renew --quiet && docker-compose restart nginx
```

## Step 8: Configure Google OAuth

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Update authorized redirect URIs:
   - `https://yourdomain.com/accounts/google/login/callback/`
   - `https://www.yourdomain.com/accounts/google/login/callback/`
3. Update your `.env` file with the credentials

## Step 9: Final Configuration

### Update settings for production:
- Ensure `DEBUG=False` in `.env`
- Set proper `ALLOWED_HOSTS`
- Configure email settings
- Set up proper logging

### Test the application:
1. Visit `https://yourdomain.com`
2. Test user registration
3. Test ticket purchase
4. Test admin functions

## Step 10: Monitoring and Maintenance

### View logs:
```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f web
docker-compose logs -f nginx
docker-compose logs -f db
```

### Backup database:
```bash
docker-compose exec db pg_dump -U postgres metro_ticket_db > backup_$(date +%Y%m%d).sql
```

### Restore database:
```bash
docker-compose exec -T db psql -U postgres metro_ticket_db < backup_file.sql
```

### Update application:
```bash
cd /opt/metro-ticket-system
git pull
docker-compose build
docker-compose up -d
docker-compose exec web python manage.py migrate
docker-compose exec web python manage.py collectstatic --noinput
```

## Troubleshooting

### Container won't start:
```bash
docker-compose logs web
docker-compose ps
```

### Database connection issues:
```bash
docker-compose exec db psql -U postgres -c "SELECT version();"
```

### Static files not loading:
```bash
docker-compose exec web python manage.py collectstatic --noinput
```

### SSL certificate issues:
```bash
certbot certificates
certbot renew --dry-run
```

### Permission issues:
```bash
sudo chown -R $USER:$USER /opt/metro-ticket-system
```

## Security Checklist

- [ ] Change default database password
- [ ] Set strong SECRET_KEY
- [ ] Set DEBUG=False
- [ ] Configure ALLOWED_HOSTS
- [ ] Set up firewall (UFW)
- [ ] Enable SSL/HTTPS
- [ ] Set up regular backups
- [ ] Configure email properly
- [ ] Set up monitoring
- [ ] Keep system updated

## Firewall Setup

```bash
# Allow SSH
ufw allow 22/tcp

# Allow HTTP and HTTPS
ufw allow 80/tcp
ufw allow 443/tcp

# Enable firewall
ufw enable

# Check status
ufw status
```

## Performance Optimization

1. **Increase Gunicorn workers** in `.env`:
   ```
   GUNICORN_WORKERS=4
   ```

2. **Enable Nginx caching** for static files (already configured)

3. **Set up database connection pooling** (if needed)

4. **Monitor resource usage**:
   ```bash
   docker stats
   ```

## Support

For issues:
1. Check logs: `docker-compose logs`
2. Verify environment variables: `docker-compose exec web env`
3. Test database connection: `docker-compose exec web python manage.py dbshell`
4. Check Nginx configuration: `docker-compose exec nginx nginx -t`

## Next Steps

### Automated Tasks (Scripts Available)

All helper scripts are in the `scripts/` directory:

1. **Initial Setup**: `./scripts/init_production.sh`
2. **Database Backup**: `./scripts/backup_db.sh` (automated via cron)
3. **Application Update**: `./scripts/update_app.sh`
4. **Health Monitoring**: `./scripts/health_check.sh`
5. **SSL Setup**: `./scripts/setup_ssl.sh`

### Additional Enhancements

- Set up automated backups (cron jobs provided in `.cron`)
- Configure monitoring (e.g., Sentry for error tracking)
- Set up CI/CD pipeline
- Configure CDN for static files
- Set up load balancing (if needed)
- Set up log aggregation (ELK stack, etc.)

