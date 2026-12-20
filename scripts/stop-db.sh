#!/usr/bin/env bash
source "$(dirname "$0")/common.sh"
"$PAPYON_PG_BIN/pg_ctl" -D "$PAPYON_DATA" stop -m fast
