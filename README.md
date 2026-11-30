# Hotspot Guard v0.3

A compact Termux + root utility to monitor devices connected to the Android hotspot using Android's `dumpsys tethering` client information.

## Features
- Live connected-device count
- Simple A, B, C… labels
- Disconnected devices disappear from the current list
- Optional friendly names stored locally
- Auto-refresh view
- No IP addresses or MAC addresses shown in the terminal

## Install
Once these files are committed to the repository's `main` branch:

```bash
curl -fsSL https://raw.githubusercontent.com/slimanabumrahell/Hotspot-Guard/main/install.sh | bash
source ~/.bashrc
```

## Usage

```bash
hg
hg -w
hg -n A "Tablet"
hg --interval 5 -w
hg -h
```

`hg -w` refreshes every 3 seconds. Press Ctrl+C to stop.
`hg -n A "Tablet"` saves a local friendly name for the currently mapped letter.

## Requirements
- Termux
- Python
- Root access (Magisk or compatible `su`)
- Android build that exposes tethering clients in `dumpsys tethering`

## Compatibility
Android vendor builds can differ in tethering diagnostics. If client information is unavailable, the tool will report it rather than guessing from DHCP lease files.

## Privacy
Device identifiers are used internally for stable letter/name mapping and stored locally in `~/.hotspot-guard` with restrictive file permissions. They are not printed in the interface.

## Scope
This release is a monitor/name-labeling tool. It does not include client blocking or firewall changes.
