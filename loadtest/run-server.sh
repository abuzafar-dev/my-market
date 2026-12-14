#!/usr/bin/env bash
# Starts the system under test for k6 / JMeter:
#   1. a throwaway PostgreSQL container (port 5440) — never the dev database;
#   2. migrations + the demo shop (100 products, a month of sales);
#   3. gunicorn on http://127.0.0.1:8000 with config.settings.perf.
#
#   ./loadtest/run-server.sh            # start (Ctrl+C stops gunicorn)
#   ./loadtest/run-server.sh --reset    # wipe the perf database first
#   WORKERS=8 ./loadtest/run-server.sh  # more gunicorn workers
set -euo pipefail

cd "$(git rev-parse --show-toplevel)"

CONTAINER=mymarket-perf-db
PORT=5440
WORKERS="${WORKERS:-4}"
PY=.venv/bin/python
export DJANGO_SETTINGS_MODULE=config.settings.perf

if [[ "${1:-}" == "--reset" ]]; then
  docker rm -f "$CONTAINER" >/dev/null 2>&1 || true
fi

if ! docker ps --format '{{.Names}}' | grep -qx "$CONTAINER"; then
  if docker ps -a --format '{{.Names}}' | grep -qx "$CONTAINER"; then
    docker start "$CONTAINER" >/dev/null
  else
    docker run -d --name "$CONTAINER" \
      -e POSTGRES_USER=perf -e POSTGRES_PASSWORD=perf -e POSTGRES_DB=mymarket_perf \
      -p "127.0.0.1:$PORT:5432" postgres:17-alpine >/dev/null
  fi
fi

echo "Postgres ($CONTAINER) kutilmoqda..."
until docker exec "$CONTAINER" pg_isready -U perf -d mymarket_perf >/dev/null 2>&1; do sleep 1; done

$PY manage.py migrate --noinput >/dev/null
$PY manage.py seed_demo

echo "gunicorn: http://127.0.0.1:8000  (workers=$WORKERS)"
# `python -m`, not .venv/bin/gunicorn: that script's shebang breaks when the
# venv has been moved along with the project.
exec $PY -m gunicorn config.wsgi:application \
  --bind 127.0.0.1:8000 --workers "$WORKERS" --timeout 60
