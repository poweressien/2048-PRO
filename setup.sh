#!/bin/bash
set -e
echo "=============================="
echo "  2048 Pro — Local Setup"
echo "=============================="

python3 --version 2>/dev/null || python --version

echo ""
echo "Creating virtual environment..."
python3 -m venv venv 2>/dev/null || python -m venv venv

echo "Activating..."
source venv/bin/activate 2>/dev/null || . venv/Scripts/activate 2>/dev/null || true

echo "Installing dependencies..."
pip install -r requirements.txt -q

if [ ! -f .env ]; then
  cp .env.example .env
  echo "Created .env — edit it if needed"
fi

echo "Running migrations..."
python manage.py migrate --run-syncdb

echo "Seeding game data..."
python manage.py seed_data

echo "Collecting static files..."
python manage.py collectstatic --noinput -v 0

echo ""
echo "=============================="
echo "  Done! Now run:"
echo "  python manage.py createsuperuser"
echo "  python manage.py runserver"
echo "  Open: http://localhost:8000"
echo "=============================="
