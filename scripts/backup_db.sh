#!/bin/bash
# Enterprise Database Backup Script
set -e

TIMESTAMP=$(date +"%Y%m%d_%H%M%S")
BACKUP_DIR="/backups"
DB_NAME="recon_db"
DB_USER="postgres"

mkdir -p $BACKUP_DIR

echo "Starting database backup..."
docker exec -t $(docker-compose ps -q db) pg_dump -U $DB_USER $DB_NAME -F c -f /var/lib/postgresql/data/db_backup_$TIMESTAMP.dump

# Copy from container to host
docker cp $(docker-compose ps -q db):/var/lib/postgresql/data/db_backup_$TIMESTAMP.dump $BACKUP_DIR/

# Optionally sync to AWS S3
# aws s3 cp $BACKUP_DIR/db_backup_$TIMESTAMP.dump s3://autofin-backups/database/

echo "Backup completed successfully!"
