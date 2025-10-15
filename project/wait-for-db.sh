#!/bin/bash
set -e

if [ -f .env.dev ]; then
    export $(grep -v '^#' .env.dev | xargs)
fi

sleep 5

until PGPASSWORD=$POSTGRES_PASSWORD psql -h "$SQL_HOST" -U "$POSTGRES_USER" -d "$POSTGRES_DB" -c '\q'; do
  >&2 echo "Postgres is unavailable - sleeping"
  sleep 2
done

>&2 echo "Postgres is up - executing command"


exec "$@"