#!/bin/bash
set -e

echo "Waiting for PostgreSQL..."
until pg_isready -h "${DB_HOST:-db}" -p "${DB_PORT:-5432}" -U "${DB_USER:-homa}"; do
  sleep 1
done
echo "PostgreSQL ready"

alembic upgrade head
echo "Migrations done"

python seed.py
echo "Seed done"

exec uvicorn app.main:app --host 0.0.0.0 --port 8001
