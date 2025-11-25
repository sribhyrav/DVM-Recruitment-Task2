# Quick Start Guide

Get the Metro Ticket System running in minutes!

## 🐳 Docker Quick Start (Recommended)

### Step 1: Setup Environment
```bash
cp env.example .env
# Edit .env and set DEBUG=True for development
```

### Step 2: Start Services
```bash
docker-compose up -d
```

### Step 3: Initialize
```bash
# Create admin user
docker-compose exec web python manage.py createsuperuser

# Load initial data
docker-compose exec web python manage.py load_initial_data
```

### Step 4: Access
- Application: http://localhost
- Admin: http://localhost/admin
- Health Check: http://localhost/health/

## 💻 Local Development Quick Start

### Step 1: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 2: Setup Database
```bash
python manage.py migrate
python manage.py load_initial_data
python manage.py createsuperuser
```

### Step 3: Run Server
```bash
python manage.py runserver
```

### Step 4: Access
- Application: http://localhost:8000
- Admin: http://localhost:8000/admin

## 🚀 Production Deployment

See **[README_DEPLOYMENT.md](README_DEPLOYMENT.md)** for 5-minute deployment guide.

## 📝 Default Credentials

After creating superuser, you can:
- Login as admin
- Access admin dashboard
- Manage stations and lines
- Monitor footfall

## 🎯 First Steps After Setup

1. **Login** as the superuser you created
2. **Add Stations**: Go to Admin Dashboard → Stations → Add Station
3. **Create Lines**: Go to Admin Dashboard → Lines → Add Line
4. **Test Purchase**: Create a regular user account and purchase a ticket
5. **Test Scanner**: Login as admin and use the scanner interface

## 🔧 Troubleshooting

**Port already in use?**
```bash
# Change port in docker-compose.yml or use different port
docker-compose up -d
```

**Database errors?**
```bash
# Reset database (development only!)
docker-compose down -v
docker-compose up -d
```

**Static files not loading?**
```bash
docker-compose exec web python manage.py collectstatic --noinput
```

## 📚 Next Steps

- Read **[README.md](README.md)** for full feature list
- Check **[SETUP.md](SETUP.md)** for detailed setup
- Review **[scripts/README.md](scripts/README.md)** for management scripts

---

**Ready to go!** 🎉

