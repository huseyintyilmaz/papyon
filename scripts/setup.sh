#!/usr/bin/env bash
source "$(dirname "$0")/common.sh"
if [ "$ConnectionStrings__Papyon" != 'Host=127.0.0.1;Port=55432;Database=papyon;Username=papyon_owner' ]; then
 echo 'setup.sh yalnız özel yerel Papyon veritabanını hazırlar. Bu komut için farklı ConnectionStrings__Papyon değerini kaldırın; özel ayarınız değiştirilmedi.'
 exit 1
fi
command -v dotnet >/dev/null || { echo 'Önce .NET 10 SDK kurun. README kurulum adımlarını izleyin.'; exit 1; }
[ -x "$PAPYON_PG_BIN/initdb" ] || { echo 'PostgreSQL araçları bulunamadı. PAPYON_PG_BIN değişkenini ayarlayın.'; exit 1; }
mkdir -p "$PAPYON_ROOT/.local" "$PAPYON_SOCKET"
chmod 700 "$PAPYON_ROOT/.local" "$PAPYON_SOCKET"
if [ ! -f "$PAPYON_DATA/PG_VERSION" ]; then
 "$PAPYON_PG_BIN/initdb" -D "$PAPYON_DATA" -U papyon_owner --auth=trust --encoding=UTF8 --locale=C >/dev/null
fi
if ! "$PAPYON_PG_BIN/pg_ctl" -D "$PAPYON_DATA" status >/dev/null 2>&1; then
 "$PAPYON_PG_BIN/pg_ctl" -D "$PAPYON_DATA" -l "$PAPYON_ROOT/.local/postgres.log" -o "-h 127.0.0.1 -p $PAPYON_PORT -k $PAPYON_SOCKET" start
fi
# Özel socket yalnız bu projeye ait instance'a bağlanır; başka DB'ye dokunulmaz.
PAPYON_DB_EXISTS="$("$PAPYON_PG_BIN/psql" -h "$PAPYON_SOCKET" -p "$PAPYON_PORT" -U papyon_owner -d postgres -Atc "SELECT 1 FROM pg_database WHERE datname='papyon'")"
if [ "$PAPYON_DB_EXISTS" != 1 ]; then
 "$PAPYON_PG_BIN/createdb" -h "$PAPYON_SOCKET" -p "$PAPYON_PORT" -U papyon_owner papyon
fi
"$PAPYON_PG_BIN/psql" -h "$PAPYON_SOCKET" -p "$PAPYON_PORT" -U papyon_owner -d papyon -v ON_ERROR_STOP=1 -f database/schema.sql
dotnet tool restore
dotnet restore src/Papyon
dotnet build src/Papyon --no-restore
dotnet run --project src/Papyon --no-build --no-launch-profile -- --seed-demo
echo 'Hazır. Başlatmak için: bash scripts/start.sh'
