#!/data/data/com.termux/files/usr/bin/bash
set -e

REPO="slimanabumrahell/Hotspot-Guard"
BRANCH="main"
BASE="https://raw.githubusercontent.com/${REPO}/${BRANCH}"

pkg install -y python curl
mkdir -p "$HOME/bin" "$HOME/.hotspot-guard"

TMP="$(mktemp)"
curl -fsSL "$BASE/src/hg.py" -o "$TMP"
# Basic check before replacing the installed command.
if ! grep -q "HOTSPOT GUARD" "$TMP" && ! grep -q "Hotspot Guard" "$TMP"; then
  echo "Downloaded file did not look like Hotspot Guard; aborting."
  rm -f "$TMP"
  exit 1
fi
install -m 700 "$TMP" "$HOME/bin/hg"
rm -f "$TMP"

if ! grep -Fq 'export PATH="$HOME/bin:$PATH"' "$HOME/.bashrc" 2>/dev/null; then
  printf '\nexport PATH="$HOME/bin:$PATH"\n' >> "$HOME/.bashrc"
fi
export PATH="$HOME/bin:$PATH"

echo
echo "Hotspot Guard v0.3 installed."
echo "Run: hg"
echo "Live view: hg -w"
