# Metro Ticket Purchasing System

A comprehensive Django-based web application for purchasing and managing metro tickets with route planning, ticket scanning, and administrative controls.

**Status**: ✅ Production Ready | **Version**: 1.0.0

## Features

### Phase 1: Basic Functionality ✅

- **Authentication System**
  - Passenger registration and login
  - Admin login with staff privileges
  - Secure password handling

- **Ticket Purchasing**
  - Dynamic pricing based on station count
  - Shortest route calculation
  - Transfer instructions
  - Wallet-based payment system

- **Passenger Features**
  - Buy tickets from one station to another
  - View ticket history with status (Active, In Use, Used, Expired)
  - Edit profile information
  - Wallet management with transaction history

- **Ticket Scanner Interface**
  - Scan tickets for entry/exit
  - Create offline tickets for passengers
  - Track ticket usage

- **Admin Interface**
  - Add new metro stations
  - Create and manage metro lines
  - Monitor daily footfall at each station
  - Start/stop metro services
  - Enable/disable ticket purchasing per line

### Phase 2: Enhanced Functionality ✅

- Google OAuth login integration
- Email notifications on ticket purchase
- OTP verification system with expiration
- PostgreSQL database support
- Multiple metro lines with shortest route calculation

### Phase 3: Deployment ✅

- Docker containerization with multi-container setup
- Nginx reverse proxy with SSL support
- Gunicorn WSGI server configuration
- DigitalOcean deployment guide
- SSL certificate setup with Let's Encrypt
- Production-ready configuration

## Installation

### Local Development

See [SETUP.md](SETUP.md) for detailed installation instructions.

### Docker Deployment

See [DEPLOYMENT.md](DEPLOYMENT.md) for production deployment guide.

**Quick Start with Docker:**
```bash
# Copy environment file
cp env.example .env
# Edit .env with your settings

# Build and start
docker-compose up -d

# Create superuser
docker-compose exec web python manage.py createsuperuser

# Load initial data
docker-compose exec web python manage.py load_initial_data
```

### Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Run migrations
python manage.py makemigrations
python manage.py migrate

# Load initial data
python manage.py load_initial_data

# Create admin user
python manage.py createsuperuser

# Run development server
python manage.py runserver
```

## Project Structure

```
metro-ticket-system/
├── metro/                      # Main Django app
│   ├── models.py              # Database models
│   ├── views.py               # View functions
│   ├── urls.py                # URL routing
│   ├── admin.py               # Admin interface
│   └── management/            # Management commands
├── metro_ticket_system/        # Django project settings
│   ├── settings.py            # Project settings
│   ├── urls.py                # Root URL config
│   └── wsgi.py                # WSGI config
├── templates/                 # HTML templates
│   ├── base.html              # Base template
│   └── metro/                 # App templates
├── data/                      # CSV data files
│   ├── stations.csv
│   ├── lines.csv
│   ├── users.csv
│   └── tickets.csv
├── manage.py                  # Django management script
├── requirements.txt           # Python dependencies
└── README.md                  # This file
```

## Database Models

- **Passenger**: Custom user model with wallet functionality
- **MetroLine**: Metro lines with color coding and status
- **Station**: Metro stations that can belong to multiple lines
- **Ticket**: Purchased tickets with route and status
- **TicketScan**: Records of ticket scans for analytics
- **WalletTransaction**: Wallet transaction history

## Pricing Model

- Base fare: ₹10.00
- Per station: ₹5.00
- Example: 3 stations = ₹10.00 + (3 × ₹5.00) = ₹25.00

## User Roles

### Passengers
- Register and create account
- Purchase tickets
- Manage wallet
- View ticket history

### Admins
- All passenger features
- Manage stations and lines
- Monitor footfall
- Control service status
- Access scanner interface

### Ticket Scanners
- Scan tickets for entry/exit
- Create offline tickets

## Technology Stack

- **Backend**: Django 4.2+
- **Database**: SQLite (Phase 1), PostgreSQL (Phase 2)
- **Frontend**: Bootstrap 5, HTML5, CSS3
- **Authentication**: Django's built-in auth system

## Development

### Running Tests

```bash
python manage.py test
```

### Creating Migrations

```bash
python manage.py makemigrations
```

### Applying Migrations

```bash
python manage.py migrate
```

## License

This project is for educational purposes. Feel free to modify and extend as needed.

## Quick Links

- **[SETUP.md](SETUP.md)** - Development setup guide
- **[DEPLOYMENT.md](DEPLOYMENT.md)** - Production deployment guide
- **[README_DEPLOYMENT.md](README_DEPLOYMENT.md)** - Quick deployment (5 minutes)
- **[CHECKLIST.md](CHECKLIST.md)** - Pre-deployment checklist
- **[scripts/README.md](scripts/README.md)** - Management scripts documentation
- **[PRODUCTION_READY.md](PRODUCTION_READY.md)** - Production readiness status

## Support

For issues or questions:
1. Check the [SETUP.md](SETUP.md) guide for development
2. Check the [DEPLOYMENT.md](DEPLOYMENT.md) guide for production
3. Review [CHECKLIST.md](CHECKLIST.md) for deployment checklist
4. Check scripts documentation: [scripts/README.md](scripts/README.md)
5. Verify all dependencies are installed
6. Ensure database migrations are applied
7. Check Docker logs: `./scripts/logs.sh`
8. Run health check: `./scripts/health_check.sh`
