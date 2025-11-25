# Quick Deployment Guide

## Prerequisites Checklist

Before deploying, ensure you have:

- [ ] DigitalOcean account and droplet created
- [ ] Domain name registered and DNS configured
- [ ] Google OAuth credentials (Client ID and Secret)
- [ ] Email SMTP credentials (for notifications)
- [ ] SSH access to your server

## Quick Start (5 Minutes)

### 1. On Your Server

```bash
# Clone repository
git clone <your-repo-url>
cd metro-ticket-system

# Copy environment file
cp env.example .env

# Edit environment variables
nano .env
```

### 2. Configure Environment Variables

Edit `.env` with your settings:
- `SECRET_KEY` - Generate with: `python3 -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"`
- `ALLOWED_HOSTS` - Your domain name
- `DB_PASSWORD` - Strong database password
- `GOOGLE_CLIENT_ID` and `GOOGLE_CLIENT_SECRET`
- `EMAIL_*` settings

### 3. Run Initialization

```bash
# Make scripts executable
chmod +x scripts/*.sh

# Run production initialization
./scripts/init_production.sh
```

### 4. Setup Domain and SSL

```bash
# Setup Django site
./scripts/setup_site.sh yourdomain.com

# Setup SSL (after DNS is propagated)
./scripts/setup_ssl.sh yourdomain.com admin@yourdomain.com
```

### 5. Enable Automated Tasks

```bash
# Setup cron jobs for backups and monitoring
crontab .cron
```

## Verification

```bash
# Check health
./scripts/health_check.sh

# Or visit
curl http://localhost/health/
```

## Common Commands

```bash
# Start services
./scripts/start.sh

# Stop services
./scripts/stop.sh

# View logs
./scripts/logs.sh

# Backup database
./scripts/backup_db.sh

# Update application
./scripts/update_app.sh
```

## Troubleshooting

See `DEPLOYMENT.md` for detailed troubleshooting guide.

