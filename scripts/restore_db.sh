#!/bin/bash
# Enterprise Database Restore Script
set -e

BACKUP_FILE=$1
DB_NAME="recon_db"
DB_USER="postgres"

if [ -z "$BACKUP_FILE" ]; then
    echo "Usage: $0 /path/to/backup_file.dump"
    exit 1
fi

if [ ! -f "$BACKUP_FILE" ]; then
    echo "Error: Backup file $BACKUP_FILE not found."
    exit 1
fi

echo "Starting database recovery from $BACKUP_FILE..."

# Copy backup file into container
docker cp "$BACKUP_FILE" $(docker-compose ps -q db):/tmp/restore.dump

echo "Dropping and recreating database to ensure clean recovery state..."
docker exec -t $(docker-compose ps -q db) dropdb -U $DB_USER --if-exists $DB_NAME
docker exec -t $(docker-compose ps -q db) createdb -U $DB_USER $DB_NAME

echo "Restoring database schema and data..."
docker exec -t $(docker-compose ps -q db) pg_restore -U $DB_USER -d $DB_NAME /tmp/restore.dump

echo "Cleaning up temp files in container..."
docker exec -t $(docker-compose ps -q db) rm /tmp/restore.dump

echo "Database recovery completed successfully!"
