# Scripts Directory

This directory contains utility scripts for managing the Metro Ticket System.

## Available Scripts

### Initialization & Setup

- **init_production.sh**: Complete production initialization
  ```bash
  ./scripts/init_production.sh
  ```

- **setup_site.sh**: Setup Django site for AllAuth
  ```bash
  ./scripts/setup_site.sh yourdomain.com
  ```

- **create_superuser.sh**: Create Django superuser
  ```bash
  ./scripts/create_superuser.sh
  ```

- **load_data.sh**: Load initial metro data
  ```bash
  ./scripts/load_data.sh
  ```

### Service Management

- **start.sh**: Start all services
  ```bash
  ./scripts/start.sh
  ```

- **stop.sh**: Stop all services
  ```bash
  ./scripts/stop.sh
  ```

- **logs.sh**: View service logs
  ```bash
  ./scripts/logs.sh          # All services
  ./scripts/logs.sh web      # Web service only
  ./scripts/logs.sh nginx    # Nginx only
  ./scripts/logs.sh db       # Database only
  ```

### Database Management

- **backup_db.sh**: Backup database
  ```bash
  ./scripts/backup_db.sh
  ```
  Backups are stored in `./backups/` directory.
  Automatically keeps last 30 backups.

- **restore_db.sh**: Restore database from backup
  ```bash
  ./scripts/restore_db.sh backups/backup_20240101_120000.sql.gz
  ```

### Updates & Maintenance

- **update_app.sh**: Update application
  ```bash
  ./scripts/update_app.sh
  ```
  This script:
  - Pulls latest code (if git is available)
  - Creates database backup
  - Rebuilds Docker images
  - Runs migrations
  - Collects static files
  - Restarts services

### SSL & Security

- **setup_ssl.sh**: Setup SSL certificate with Let's Encrypt
  ```bash
  ./scripts/setup_ssl.sh yourdomain.com admin@yourdomain.com
  ```

### Monitoring

- **health_check.sh**: Check system health
  ```bash
  ./scripts/health_check.sh
  ```
  Checks:
  - Docker containers status
  - Database connectivity
  - Web service availability
  - Nginx configuration

### Cleanup

- **cleanup.sh**: Clean up containers and volumes
  ```bash
  ./scripts/cleanup.sh        # Stop containers
  ./scripts/cleanup.sh --all  # Remove everything (containers, volumes, images)
  ```

## Making Scripts Executable

If scripts are not executable, run:
```bash
chmod +x scripts/*.sh
```

## Usage Examples

### First Time Setup
```bash
# 1. Initialize production
./scripts/init_production.sh

# 2. Setup site domain
./scripts/setup_site.sh yourdomain.com

# 3. Create superuser
./scripts/create_superuser.sh

# 4. Load initial data
./scripts/load_data.sh
```

### Daily Operations
```bash
# Start services
./scripts/start.sh

# View logs
./scripts/logs.sh

# Backup database
./scripts/backup_db.sh

# Health check
./scripts/health_check.sh
```

### Updates
```bash
# Update application
./scripts/update_app.sh
```

### Troubleshooting
```bash
# Check health
./scripts/health_check.sh

# View logs
./scripts/logs.sh web
./scripts/logs.sh nginx
./scripts/logs.sh db
```

## Notes

- All scripts should be run from the project root directory
- Scripts use `docker-compose` commands
- Database backups are automatically compressed
- Health check script can be used in monitoring systems
- Update script creates automatic backups before updating

