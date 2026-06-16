#!/bin/bash
# 2048 Pro — Quick local setup script
set -e

echo "=============================="
echo "  2048 Pro — Setup Script"
echo "=============================="

# Check Python
python3 --version || { echo "Python 3 required"; exit 1; }

# Create venv
echo "Creating virtual environment..."
python3 -m venv venv
source venv/bin/activate

# Install deps
echo "Installing dependencies..."
pip install -r requirements.txt

# Copy env file
if [ ! -f .env ]; then
  cp .env.example .env
  echo "Created .env from .env.example — please edit it with your settings"
fi

# Migrate
echo "Running migrations..."
python manage.py migrate

# Seed data
echo "Seeding initial game data..."
python manage.py seed_data

# Collect static
echo "Collecting static files..."
python manage.py collectstatic --noinput

echo ""
echo "=============================="
echo "  Setup complete!"
echo "=============================="
echo ""
echo "Next steps:"
echo "  1. Edit .env with your DATABASE_URL, SECRET_KEY, email settings"
echo "  2. Run: python manage.py createsuperuser"
echo "  3. Run: python manage.py runserver"
echo "  4. Visit: http://localhost:8000"
echo ""
echo "For the full stack (with Celery + Redis):"
echo "  docker-compose up --build"
