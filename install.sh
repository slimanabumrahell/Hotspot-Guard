#!/data/data/com.termux/files/usr/bin/bash
set -e

pkg install -y python
mkdir -p "$HOME/bin" "$HOME/.hotspot-guard"
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
cp "$SCRIPT_DIR/src/hg.py" "$HOME/bin/hg"
chmod +x "$HOME/bin/hg"

case ":$PATH:" in
  *":$HOME/bin:"*) ;;
  *) echo 'export PATH="$HOME/bin:$PATH"' >> "$HOME/.bashrc" ;;
esac

echo
echo "Installed. Restart Termux or run:"
echo 'source ~/.bashrc'
echo 'hg'
