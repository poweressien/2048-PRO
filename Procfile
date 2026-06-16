web: gunicorn game2048.wsgi:application --bind 0.0.0.0:$PORT --workers 2 --timeout 120
worker: celery -A game2048 worker --loglevel=info
beat: celery -A game2048 beat --loglevel=info
