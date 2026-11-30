# Hotspot Guard v0.2

Minimal Termux/root hotspot client monitor for Android builds where `dumpsys tethering` exposes the `Client Information` section.

## Features
- Connected count and lettered list
- No IP or MAC shown in the interface
- Reads live clients from `dumpsys tethering`
- Remembers letters for previously seen clients
- Custom friendly names saved locally
- Live refresh mode

## Install
After uploading files to the repository root:

```bash
curl -fsSL https://raw.githubusercontent.com/slimanabumrahell/Hotspot-Guard/main/install.sh | bash
source ~/.bashrc
hg
```

## Commands

```bash
hg
hg -w
hg -n A "My tablet"
hg -h
```

`hg -w` refreshes every 3 seconds; Ctrl+C exits.
`hg -n A "name"` assigns a local display name to the client currently mapped to A.

## Important
This version is monitoring and name-labeling only. It does not implement blocking/unblocking yet. Android tethering firewall behavior is vendor-dependent; we will test detection and stable identity first before adding any network-control feature.

Client names are not exposed by the Android `Client Information` output in some builds, so the tool uses `Device A` etc. and lets you set local aliases.

## Files
- `src/hg.py`: main script
- `install.sh`: installer

## Privacy
Client MAC addresses are used internally to maintain letter/name mapping and stored locally in `~/.hotspot-guard` with restricted file permissions. They are not printed in the user interface.
