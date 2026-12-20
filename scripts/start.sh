#!/usr/bin/env bash
source "$(dirname "$0")/common.sh"
if ! "$PAPYON_PG_BIN/pg_ctl" -D "$PAPYON_DATA" status >/dev/null 2>&1; then
 "$PAPYON_PG_BIN/pg_ctl" -D "$PAPYON_DATA" -l "$PAPYON_ROOT/.local/postgres.log" -o "-h 127.0.0.1 -p $PAPYON_PORT -k $PAPYON_SOCKET" start
fi
dotnet run --project src/Papyon --no-launch-profile --urls http://localhost:5080
