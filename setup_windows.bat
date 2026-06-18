@echo off
echo ==============================
echo   2048 Pro - Windows Setup
echo ==============================

python --version
if errorlevel 1 (
    echo Python not found. Install from python.org first.
    pause
    exit /b 1
)

echo Creating virtual environment...
python -m venv venv

echo Activating...
call venv\Scripts\activate.bat

echo Installing dependencies...
pip install -r requirements.txt

if not exist .env (
    copy .env.example .env
    echo Created .env file
)

echo Running migrations...
python manage.py migrate --run-syncdb

echo Seeding game data...
python manage.py seed_data

echo Collecting static files...
python manage.py collectstatic --noinput

echo.
echo ==============================
echo   Done! Run these next:
echo   python manage.py createsuperuser
echo   python manage.py runserver
echo   Open: http://localhost:8000
echo ==============================
pause
