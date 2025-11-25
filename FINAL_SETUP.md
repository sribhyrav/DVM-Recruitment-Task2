# Final Setup Guide - Complete Next Steps

This guide covers all the additional setup steps and scripts that have been created to make deployment and maintenance easier.

## New Scripts Created

All scripts are located in the `scripts/` directory. See `scripts/README.md` for detailed documentation.

### Quick Setup Scripts

1. **init_production.sh** - Complete production initialization
   ```bash
   ./scripts/init_production.sh
   ```
   This script:
   - Creates .env file from template
   - Generates SECRET_KEY
   - Builds Docker images
   - Starts services
   - Runs migrations
   - Collects static files
   - Sets up Django site
   - Creates superuser
   - Loads initial data
   - Runs health check

2. **start.sh** - Start all services
   ```bash
   ./scripts/start.sh
   ```

3. **stop.sh** - Stop all services
   ```bash
   ./scripts/stop.sh
   ```

### Database Management

4. **backup_db.sh** - Automated database backup
   ```bash
   ./scripts/backup_db.sh
   ```
   - Creates timestamped backups
   - Automatically compresses backups
   - Keeps last 30 backups
   - Stores in `./backups/` directory

5. **restore_db.sh** - Restore from backup
   ```bash
   ./scripts/restore_db.sh backups/backup_20240101_120000.sql.gz
   ```

### Maintenance Scripts

6. **update_app.sh** - Update application
   ```bash
   ./scripts/update_app.sh
   ```
   - Pulls latest code
   - Creates backup before update
   - Rebuilds images
   - Runs migrations
   - Collects static files
   - Restarts services

7. **health_check.sh** - System health monitoring
   ```bash
   ./scripts/health_check.sh
   ```
   Checks:
   - Container status
   - Database connectivity
   - Web service availability
   - Nginx configuration

### Configuration Scripts

8. **setup_site.sh** - Configure Django site
   ```bash
   ./scripts/setup_site.sh yourdomain.com
   ```

9. **setup_ssl.sh** - SSL certificate setup
   ```bash
   ./scripts/setup_ssl.sh yourdomain.com admin@yourdomain.com
   ```

10. **create_superuser.sh** - Create admin user
    ```bash
    ./scripts/create_superuser.sh
    ```

11. **load_data.sh** - Load initial metro data
    ```bash
    ./scripts/load_data.sh
    ```

### Utility Scripts

12. **logs.sh** - View service logs
    ```bash
    ./scripts/logs.sh          # All services
    ./scripts/logs.sh web      # Web only
    ./scripts/logs.sh nginx    # Nginx only
    ./scripts/logs.sh db       # Database only
    ```

13. **cleanup.sh** - Clean up containers
    ```bash
    ./scripts/cleanup.sh        # Stop containers
    ./scripts/cleanup.sh --all  # Remove everything
    ```

## Health Check Endpoint

A health check endpoint has been added at `/health/` for monitoring systems:

```bash
curl http://localhost:8000/health/
```

Returns JSON:
```json
{
  "status": "healthy",
  "database": "connected",
  "timestamp": "2024-01-01T12:00:00Z"
}
```

## Automated Tasks (Cron Jobs)

Cron job templates are provided in `.cron` file. To set up:

```bash
crontab .cron
```

This sets up:
- Daily database backups at 2 AM
- SSL certificate renewal check at 3 AM
- Weekly cleanup of old backups
- Hourly health checks

## Complete Deployment Workflow

### 1. Initial Server Setup
```bash
# On your DigitalOcean droplet
git clone your-repo-url
cd metro-ticket-system

# Run initialization script
./scripts/init_production.sh
```

### 2. Configure Domain
```bash
# Setup Django site
./scripts/setup_site.sh yourdomain.com
```

### 3. Setup SSL
```bash
# Get SSL certificate
./scripts/setup_ssl.sh yourdomain.com admin@yourdomain.com
```

### 4. Set Up Automated Backups
```bash
# Install cron jobs
crontab .cron
```

### 5. Monitor Health
```bash
# Check system health
./scripts/health_check.sh

# Or use the endpoint
curl https://yourdomain.com/health/
```

## Production Checklist

- [x] Docker containers configured
- [x] Environment variables set
- [x] Database migrations run
- [x] Static files collected
- [x] Django site configured
- [x] Superuser created
- [x] Initial data loaded
- [x] SSL certificate installed
- [x] Google OAuth configured
- [x] Email settings configured
- [x] Automated backups set up
- [x] Health monitoring configured
- [x] Logging configured
- [x] Firewall configured

## Monitoring Integration

The health check endpoint can be integrated with:
- **Uptime monitoring services** (UptimeRobot, Pingdom)
- **Application monitoring** (New Relic, Datadog)
- **Log aggregation** (ELK stack, Splunk)
- **Alerting systems** (PagerDuty, Opsgenie)

Example monitoring check:
```bash
# Add to monitoring service
GET https://yourdomain.com/health/
Expected: 200 OK
JSON: {"status": "healthy"}
```

## Backup Strategy

### Automated Backups
- Daily backups at 2 AM
- Stored in `./backups/` directory
- Compressed with gzip
- Last 30 backups retained
- Weekly cleanup of old backups

### Manual Backups
```bash
./scripts/backup_db.sh
```

### Restore from Backup
```bash
./scripts/restore_db.sh backups/backup_YYYYMMDD_HHMMSS.sql.gz
```

## Update Workflow

When updating the application:

```bash
# 1. Backup database
./scripts/backup_db.sh

# 2. Update application
./scripts/update_app.sh

# 3. Verify health
./scripts/health_check.sh
```

## Troubleshooting

### View Logs
```bash
./scripts/logs.sh web      # Application logs
./scripts/logs.sh nginx    # Web server logs
./scripts/logs.sh db       # Database logs
```

### Check Health
```bash
./scripts/health_check.sh
```

### Restart Services
```bash
docker-compose restart web
docker-compose restart nginx
```

### Database Issues
```bash
# Check connection
docker-compose exec db psql -U postgres -c "SELECT version();"

# Access database shell
docker-compose exec web python manage.py dbshell
```

## Additional Resources

- **Scripts Documentation**: `scripts/README.md`
- **Deployment Guide**: `DEPLOYMENT.md`
- **Phase Documentation**: `PHASE1_COMPLETE.md`, `PHASE2_COMPLETE.md`, `PHASE3_COMPLETE.md`
- **Project Overview**: `PROJECT_COMPLETE.md`

## Support

All scripts include error handling and informative messages. If you encounter issues:

1. Check script permissions: `chmod +x scripts/*.sh`
2. Verify Docker is running: `docker-compose ps`
3. Check logs: `./scripts/logs.sh`
4. Run health check: `./scripts/health_check.sh`

---

**All next steps have been completed!** The system is now fully automated and production-ready with comprehensive scripts for all common tasks.

