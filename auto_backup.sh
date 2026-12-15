#!/usr/bin/env bash
set -euo pipefail

BACKUP_DIR="./backups"
DATE=$(date +%Y_%m_%d_%H%M)
BACKUP_FILE="$BACKUP_DIR/edgebiogate_backup_$DATE.tar.gz"

mkdir -p "$BACKUP_DIR"

docker compose exec -T db sh -c 'pg_dump -U "$POSTGRES_USER" -d "$POSTGRES_DB" --clean --if-exists' > ./full_db_backup.sql

tar --exclude="./backups" --exclude="./frontend/app/node_modules" --exclude="./frontend/app/.next" -czf "$BACKUP_FILE" .

FIRST_BACKUP=$(ls -tr "$BACKUP_DIR"/edgebiogate_backup_*.tar.gz 2>/dev/null | head -n 1 || true)
if [ -n "$FIRST_BACKUP" ]; then
  ls -t "$BACKUP_DIR"/edgebiogate_backup_*.tar.gz 2>/dev/null | grep -vF "$FIRST_BACKUP" | tail -n +4 | xargs -r rm -f
fi

if [ -f "$BACKUP_FILE" ]; then
  FILE_SIZE=$(du -h "$BACKUP_FILE" | cut -f1)
  echo "Backup created: $BACKUP_FILE ($FILE_SIZE)"
  docker compose exec -T backend python3 -c "import sys; sys.path.append('/app/app'); from main import send_system_email, get_disk_metrics, log_system_action; m = get_disk_metrics(); msg = f'Backup created: $(basename "$BACKUP_FILE") ($FILE_SIZE) | Disk free: {m.get(\"free_gb\", \"N/A\")} GB'; send_system_email('EdgeBioGate Weekly Backup', msg); log_system_action(None, 'Weekly Backup', msg, 'Auto-Backup')" 2>/dev/null || true
fi
