#!/data/data/com.termux/files/usr/bin/bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "$0")" && pwd)"
BIN_DIR="$HOME/bin"
STATE_DIR="$HOME/.hotspot-guard"

mkdir -p "$BIN_DIR" "$STATE_DIR"

# Back up the previous executable, if present.
if [ -f "$BIN_DIR/hg" ]; then
    cp -p "$BIN_DIR/hg" "$BIN_DIR/hg.backup.$(date +%Y%m%d-%H%M%S)"
fi

install -m 700 "$ROOT_DIR/hg" "$BIN_DIR/hg"
install -m 700 "$ROOT_DIR/dhcp_names.py" "$STATE_DIR/dhcp_names.py"

# Do not overwrite existing clients.json, names.json, or dhcp_names.json.
touch "$STATE_DIR/clients.json" "$STATE_DIR/names.json" "$STATE_DIR/dhcp_names.json"
chmod 600 "$STATE_DIR/clients.json" "$STATE_DIR/names.json" "$STATE_DIR/dhcp_names.json"

echo
echo "Hotspot Guard v0.6 installed."
echo "Existing device mappings and saved names were preserved."
echo "Run: hg"
