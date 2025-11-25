# Metro Ticket System - Setup Guide

## Phase 1: Basic Functionality

This guide will help you set up and run the Metro Ticket Purchasing System.

## Prerequisites

- Python 3.8 or higher
- pip (Python package installer)

## Installation Steps

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Run Database Migrations

```bash
python manage.py makemigrations
python manage.py migrate
```

### 3. Load Initial Data

Load stations and lines from CSV files:

```bash
python manage.py load_initial_data
```

### 4. Create a Superuser (Admin)

```bash
python manage.py createsuperuser
```

Follow the prompts to create an admin account. This account will have access to:
- Admin dashboard
- Station management
- Line management
- Footfall monitoring
- Ticket scanner interface

### 5. Run the Development Server

```bash
python manage.py runserver
```

The application will be available at `http://127.0.0.1:8000/`

## User Roles

### 1. Passengers
- Register and login
- Purchase tickets
- View ticket history
- Manage wallet balance
- Edit profile

### 2. Admins
- All passenger features
- Manage metro stations
- Manage metro lines
- Monitor daily footfall
- Start/stop metro services
- Enable/disable ticket purchasing per line
- Access ticket scanner interface

### 3. Ticket Scanners
- Scan tickets for entry/exit
- Create offline tickets for passengers

## Features

### Passenger Features
- **Buy Tickets**: Select origin and destination stations to purchase tickets
- **My Tickets**: View all purchased tickets with status (Active, In Use, Used, Expired)
- **Wallet**: Add money to wallet and view transaction history
- **Profile**: Edit personal information

### Admin Features
- **Station Management**: Add new metro stations and assign them to lines
- **Line Management**: Create metro lines, manage stations, toggle active status
- **Footfall Monitoring**: View daily footfall statistics per station
- **Service Control**: Start/stop metro services and enable/disable ticket purchasing

### Ticket Scanner Features
- **Scan Tickets**: Scan tickets for entry or exit at stations
- **Offline Tickets**: Create tickets for passengers paying offline (marked as used immediately)

## Ticket Status

- **Active**: Ticket purchased but not yet used
- **In Use**: Ticket scanned for entry, passenger is on the metro
- **Used**: Ticket scanned for exit, journey completed
- **Expired**: Ticket expired (not yet implemented in Phase 1)

## Pricing Model

- Base fare: ₹10.00
- Per station: ₹5.00
- Example: 3 stations = ₹10.00 + (3 × ₹5.00) = ₹25.00

## Database Models

- **Passenger**: Custom user model with wallet balance
- **MetroLine**: Metro lines with color coding
- **Station**: Metro stations that can belong to multiple lines
- **Ticket**: Purchased tickets with route information
- **TicketScan**: Records of ticket scans for footfall tracking
- **WalletTransaction**: Wallet transaction history

## Next Steps

### Phase 2: Enhanced Functionality
- Google OAuth login
- Email notifications
- OTP verification
- PostgreSQL migration
- Multiple metro lines with shortest route calculation

### Phase 3: Deployment
- Docker containerization
- Nginx configuration
- Gunicorn setup
- DigitalOcean deployment
- SSL certificate with Let's Encrypt

## Troubleshooting

### Database Issues
If you encounter database errors:
```bash
python manage.py migrate --run-syncdb
```

### Static Files
Collect static files for production:
```bash
python manage.py collectstatic
```

### Load Data Issues
If initial data doesn't load, check:
- CSV files exist in `data/` directory
- File permissions are correct
- CSV format matches expected structure

## Development Notes

- The system uses SQLite by default (Phase 1)
- All prices are stored as Decimal for accuracy
- Ticket IDs are auto-generated (format: TKT-XXXXXXXX)
- Station connections are inferred from line membership

