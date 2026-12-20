#!/usr/bin/env bash
set -euo pipefail
PAPYON_INSTALLER="$(mktemp)"
trap 'rm -f "$PAPYON_INSTALLER"' EXIT
curl -fsSL https://dot.net/v1/dotnet-install.sh -o "$PAPYON_INSTALLER"
bash "$PAPYON_INSTALLER" --channel 10.0 --install-dir "$HOME/.dotnet" --no-path
echo 'SDK kullanıcı klasörüne kuruldu. Kabuk ayarlarınız değiştirilmedi.'
