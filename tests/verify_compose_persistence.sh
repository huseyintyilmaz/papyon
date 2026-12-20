#!/usr/bin/env bash
# Yalnız bu kontrolün eklediği geçici duyuruyu temizler.
set -euo pipefail
cd "$(dirname "$0")/.."
PAPYON_PERSIST_TITLE="Kalıcılık kontrolü $(date +%s)"
query() {
    docker compose exec -T db psql -U papyon_owner -d papyon -v ON_ERROR_STOP=1 -Atq -c "$1"
}
cleanup() {
    query "DELETE FROM \"Announcements\" WHERE \"Title\"='$PAPYON_PERSIST_TITLE';" > /dev/null || true
}
trap cleanup EXIT
query "INSERT INTO \"Announcements\" (\"Title\",\"Body\",\"AuthorId\") SELECT '$PAPYON_PERSIST_TITLE','Geçici kayıt',\"Id\" FROM \"AppUsers\" WHERE \"Email\"='yonetici@papyon.test';" > /dev/null
docker compose down
docker compose up -d
test "$(query "SELECT count(*) FROM \"Announcements\" WHERE \"Title\"='$PAPYON_PERSIST_TITLE';")" = 1
echo 'Veritabanı, konteynerler yeniden oluşturulduktan sonra kaydı korudu.'
