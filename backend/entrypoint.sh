#!/bin/bash

echo "Waiting for postgres..."
while ! nc -z db 5432; do
  sleep 0.1
done
echo "PostgreSQL started"

echo "Waiting for redis..."
while ! nc -z redis 6379; do
  sleep 0.1
done
echo "Redis started"

python manage.py makemigrations
python manage.py migrate
python manage.py collectstatic --noinput

exec gunicorn crypto_detection.wsgi:application --bind 0.0.0.0:8000 --workers 4
