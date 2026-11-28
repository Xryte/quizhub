#!/bin/sh
# Выполняется при каждом старте контейнера web
set -e

echo ">>> Применяю миграции..."
python manage.py migrate --noinput

echo ">>> Собираю статику..."
python manage.py collectstatic --noinput

echo ">>> Загружаю демо-данные..."
python manage.py seed_demo

echo ">>> Запускаю сервер: $*"
exec "$@"
