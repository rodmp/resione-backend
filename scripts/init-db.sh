#!/bin/bash
# Script para inicializar la base de datos

set -e

echo "Waiting for PostgreSQL to be ready..."
while ! pg_isready -h db -U ${POSTGRES_USER:-resione_user} -d ${POSTGRES_DB:-resione_db}; do
  sleep 1
done

echo "Running database migrations..."
alembic upgrade head

echo "Database initialization complete!"

