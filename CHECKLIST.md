# Pre-Deployment Checklist

Use this checklist to ensure everything is ready before deployment.

## Environment Setup

- [ ] DigitalOcean droplet created (Ubuntu 22.04 LTS recommended)
- [ ] Domain name registered
- [ ] DNS A records configured (pointing to droplet IP)
- [ ] SSH access to server configured
- [ ] Firewall configured (ports 22, 80, 443 open)

## Application Configuration

- [ ] `.env` file created from `env.example`
- [ ] `SECRET_KEY` generated and set
- [ ] `DEBUG=False` for production
- [ ] `ALLOWED_HOSTS` includes your domain
- [ ] Database credentials configured
- [ ] Google OAuth credentials configured
- [ ] Email SMTP settings configured

## Google OAuth Setup

- [ ] Google Cloud Console project created
- [ ] OAuth 2.0 credentials created
- [ ] Authorized redirect URIs configured:
  - `https://yourdomain.com/accounts/google/login/callback/`
  - `https://www.yourdomain.com/accounts/google/login/callback/`
- [ ] Client ID and Secret added to `.env`

## Server Setup

- [ ] Docker installed
- [ ] Docker Compose installed
- [ ] Git installed
- [ ] Repository cloned
- [ ] Scripts made executable: `chmod +x scripts/*.sh`

## Initial Deployment

- [ ] `./scripts/init_production.sh` completed successfully
- [ ] Database migrations run
- [ ] Static files collected
- [ ] Django site configured: `./scripts/setup_site.sh yourdomain.com`
- [ ] Superuser created
- [ ] Initial data loaded (optional)

## SSL Certificate

- [ ] DNS propagation verified
- [ ] SSL certificate obtained: `./scripts/setup_ssl.sh`
- [ ] Nginx configuration updated with certificate paths
- [ ] HTTPS working correctly
- [ ] HTTP to HTTPS redirect working

## Automated Tasks

- [ ] Cron jobs installed: `crontab .cron`
- [ ] Database backups scheduled
- [ ] SSL renewal configured
- [ ] Health checks scheduled

## Testing

- [ ] Application accessible via domain
- [ ] User registration works
- [ ] User login works
- [ ] Google OAuth login works
- [ ] Ticket purchase works
- [ ] OTP verification works
- [ ] Email notifications received
- [ ] Admin dashboard accessible
- [ ] Ticket scanning works
- [ ] Health check endpoint responds

## Security

- [ ] `DEBUG=False` in production
- [ ] Strong `SECRET_KEY` set
- [ ] Database password is strong
- [ ] Firewall configured
- [ ] SSL certificate installed
- [ ] Security headers enabled in Nginx
- [ ] Regular backups scheduled

## Monitoring

- [ ] Health check endpoint tested
- [ ] Logs accessible
- [ ] Monitoring configured (optional)
- [ ] Alert system set up (optional)

## Documentation

- [ ] Team has access to documentation
- [ ] Deployment procedures documented
- [ ] Backup/restore procedures known
- [ ] Update procedures documented

## Post-Deployment

- [ ] Application tested thoroughly
- [ ] Performance acceptable
- [ ] Error tracking configured (optional)
- [ ] Analytics configured (optional)
- [ ] User documentation ready

---

**Status**: Ready for deployment when all items are checked.

