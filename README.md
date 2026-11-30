# Hotspot Guard

A small Termux + root utility for viewing hotspot clients by friendly name and letter, and managing a local block list.

> **Compatibility note:** Android hotspot internals vary by manufacturer and Android version. Client names may be unavailable; those clients appear as `Unknown Device`. Blocking uses a MAC-based iptables rule and may not work on every tethering implementation. Test on your own hotspot.

## Display

- Connected-client count
- Lettered list (`A`, `B`, `C`...)
- Device names only (no IP/MAC shown)
- Refresh on demand

## Commands

```bash
hg
hg -r
hg -b B
hg -u B
hg -l
hg -h
```

- `hg` / `hg -r`: show current clients
- `hg -b LETTER`: block a currently listed client
- `hg -u LETTER`: remove the block for a client
- `hg -l`: show blocked entries by letter and saved name

Letters are assigned alphabetically by display name for each current scan. The internal mapping is stored privately in `~/.hotspot-guard/`; addresses are not printed by the interface.

## Install in Termux

After publishing this repository under your GitHub username:

```
mkdir -p ~/bin && curl -fsSL https://raw.githubusercontent.com/slimanabumrahell/Hotspot-Guard/main/src/hg.py -o ~/bin/hg && chmod +x ~/bin/hg && echo 'export PATH="$HOME/bin:$PATH"' >> ~/.bashrc && source ~/.bashrc
```

Then:

```bash
hg
```

## Manual install

```bash
pkg install python -y
mkdir -p ~/bin
cp src/hg.py ~/bin/hg
chmod +x ~/bin/hg
echo 'export PATH="$HOME/bin:$PATH"' >> ~/.bashrc
source ~/.bashrc
```

## Requirements

- Termux
- Root access (Magisk/SU) for reading tethering data and applying block rules
- `iptables` available in root environment

## Privacy

The UI deliberately omits IP and MAC addresses. The script stores client identifiers locally so that block/unblock operations can work. Do not share the private state folder.

## License

MIT
