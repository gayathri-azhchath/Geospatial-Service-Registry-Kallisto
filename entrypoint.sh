#!/bin/bash
set -e

mkdir -p data

python manage.py makemigrations users
python manage.py migrate

exec python manage.py runserver 0.0.0.0:8000