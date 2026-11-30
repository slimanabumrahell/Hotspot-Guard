#!/data/data/com.termux/files/usr/bin/bash
set -e
REPO="slimanabumrahell/Hotspot-Guard"
BRANCH="main"
BASE="https://raw.githubusercontent.com/$REPO/$BRANCH"
mkdir -p "$HOME/bin" "$HOME/.hotspot-guard"
pkg install -y python curl
curl -fsSL "$BASE/src/hg.py" -o "$HOME/bin/hg"
chmod +x "$HOME/bin/hg"
if ! grep -Fq 'export PATH="$HOME/bin:$PATH"' "$HOME/.bashrc" 2>/dev/null; then
  echo 'export PATH="$HOME/bin:$PATH"' >> "$HOME/.bashrc"
fi
export PATH="$HOME/bin:$PATH"
echo
echo "Installed Hotspot Guard v0.2"
echo "Run: hg"
