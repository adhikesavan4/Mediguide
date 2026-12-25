#!/usr/bin/env bash
set -euo pipefail

export FLASK_APP=run.py

echo "Running database migrations..."
flask db upgrade

echo "Ensuring seed data exists..."
python seed/seed_data.py

PORT="${PORT:-5000}"
echo "Starting MediGuide AI with Gunicorn on 0.0.0.0:${PORT}..."
exec gunicorn run:app \
  --bind "0.0.0.0:${PORT}" \
  --workers "${WEB_CONCURRENCY:-2}" \
  --threads 4 \
  --timeout 120 \
  --access-logfile - \
  --error-logfile -
