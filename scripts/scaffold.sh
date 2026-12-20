#!/usr/bin/env bash
source "$(dirname "$0")/common.sh"
# Bağlantı değeri komut satırına veya üretilen C# koduna yazılmaz.
dotnet tool restore
dotnet ef dbcontext scaffold Name=ConnectionStrings:Papyon Npgsql.EntityFrameworkCore.PostgreSQL --project src/Papyon --context PapyonDbContext --context-dir Data --output-dir Models --no-onconfiguring --force
