#!/usr/bin/env bash
set -euo pipefail
PAPYON_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
export DOTNET_ROOT="${DOTNET_ROOT:-$HOME/.dotnet}"
export PATH="$DOTNET_ROOT:$PATH"
export DOTNET_CLI_TELEMETRY_OPTOUT=1
export DOTNET_NOLOGO=1
PAPYON_PG_BIN="${PAPYON_PG_BIN:-/opt/homebrew/opt/postgresql@15/bin}"
if [ ! -x "$PAPYON_PG_BIN/pg_ctl" ]; then
 PAPYON_PG_BIN="$(dirname "$(command -v pg_ctl || true)")"
fi
PAPYON_DATA="$PAPYON_ROOT/.local/postgres"
PAPYON_SOCKET="$PAPYON_ROOT/.local/socket"
PAPYON_PORT=55432
export ConnectionStrings__Papyon="${ConnectionStrings__Papyon:-Host=127.0.0.1;Port=55432;Database=papyon;Username=papyon_owner}"
cd "$PAPYON_ROOT"
