#!/bin/bash
BACKUP_DIR="./backups"
DATE=$(date +%Y_%m_%d_%H%M)
BACKUP_FILE="$BACKUP_DIR/aks_weekly_backup_$DATE.tar.gz"

mkdir -p "$BACKUP_DIR"

# 1. PostgreSQL bazasÄ±nÄ±n tam nÃ¼sxÉ™sini (SQL Dump) Ã§Ä±xarÄ±rÄ±q
docker compose -f $(pwd)/docker-compose.yml exec -T db sh -c 'pg_dump -U "$POSTGRES_USER" -d "$POSTGRES_DB" --clean --if-exists' > $(pwd)/full_db_backup.sql

# 2. KodlarÄ±, baza dump-nÄ± vÉ™ storage (ÅŸÉ™killÉ™r + konfiqurasiya) qovluÄŸunu tÉ™k arxivÉ™ sÄ±xÄ±rÄ±q
tar --exclude='$(pwd)/frontend/app/node_modules' \
    --exclude='$(pwd)/frontend/app/.next' \
    --exclude='$(pwd)/postgres_data' \
    -czf "$BACKUP_FILE" $(pwd)

# 3. Ä°lk (É™n kÃ¶hnÉ™) baza nÃ¼sxÉ™sini qoruyuruq vÉ™ yalnÄ±z É™n yeni 3 nÃ¼sxÉ™ni saxlayÄ±b, aradakÄ±larÄ± silirik
FIRST_BACKUP=$(ls -tr "$BACKUP_DIR"/aks_weekly_backup_*.tar.gz 2>/dev/null | head -n 1)
ls -t "$BACKUP_DIR"/aks_weekly_backup_*.tar.gz 2>/dev/null | grep -vF "$FIRST_BACKUP" | tail -n +4 | xargs -I {} rm -f "{}"

# 4. YaranmÄ±ÅŸ faylÄ±n hÉ™cmini vÉ™ Ã¼mumi backup sayÄ±nÄ± hesablayÄ±b Email + Audit Log gÃ¶ndÉ™ririk
if [ -f "$BACKUP_FILE" ]; then
    FILE_SIZE=$(du -h "$BACKUP_FILE" | cut -f1)
    TOTAL_BACKUPS=$(ls -1 "$BACKUP_DIR"/aks_weekly_backup_*.tar.gz 2>/dev/null | wc -l)

    docker compose -f $(pwd)/docker-compose.yml exec -T backend python3 -c "
import sys
sys.path.append('/app/app')
from main import send_system_email, get_disk_metrics, log_system_action

m = get_disk_metrics()
subject = 'âœ… AKS Server - HÉ™ftÉ™lik Ehtiyat NÃ¼sxÉ™ (Backup) UÄŸurla AlÄ±ndÄ±'
body = f'''HÃ¶rmÉ™tli Administrator,

AKS (AÄŸÄ±llÄ± KeÃ§id Sistemi) serverinin hÉ™ftÉ™lik tam ehtiyat nÃ¼sxÉ™si (VerilÉ™nlÉ™r bazasÄ±, ÅžÉ™killÉ™r vÉ™ Kodlar) uÄŸurla yaradÄ±ldÄ±.

ðŸ“¦ Backup DetallarÄ±:
- FaylÄ±n adÄ±: $(basename "$BACKUP_FILE")
- FaylÄ±n hÉ™cmi: $FILE_SIZE
- Saxlanma yeri: ./backups/
- ServerdÉ™ki aktiv backup sayÄ±: $TOTAL_BACKUPS É™dÉ™d (Ä°lk nÃ¼sxÉ™ hÉ™miÅŸÉ™ qorunur, yalnÄ±z son 3 hÉ™ftÉ™nin nÃ¼sxÉ™si saxlanÄ±lÄ±r)

ðŸ’¾ Cari Server Disk VÉ™ziyyÉ™ti:
- Ãœmumi HÉ™cm: {m['total_gb']} GB
- Ä°stifadÉ™ Olunan: {m['used_gb']} GB ({m['percent']}%)
- BoÅŸ Qalan YaddaÅŸ: {m['free_gb']} GB
'''
try:
    send_system_email(subject, body)
    log_system_action(None, 'HÉ™ftÉ™lik Backup AlÄ±ndÄ±', 'Fayl: $(basename "$BACKUP_FILE") ($FILE_SIZE) yaradÄ±ldÄ± vÉ™ email gÃ¶ndÉ™rildi.', 'Avto-Backup')
except Exception as e:
    log_system_action(None, 'HÉ™ftÉ™lik Backup AlÄ±ndÄ±', f'Fayl: $(basename "$BACKUP_FILE") ($FILE_SIZE) yaradÄ±ldÄ± (Email xÉ™tasÄ±: {e})', 'Avto-Backup')
"
fi

