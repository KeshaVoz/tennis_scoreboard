#!/bin/sh

echo "Waiting for PostgreSQL..."
while ! nc -z "$DB__HOST" "$DB__PORT"; do
    sleep 1
done
echo "PostgreSQL is ready"

echo "Alembic migrations..."
alembic upgrade head

echo "Starting applications with arguments: $@"
exec "$@"