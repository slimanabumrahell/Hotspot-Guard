# Hotspot Guard

**Version:** 0.6  
**Platform:** Android + Termux  
**Requirement:** Root access (Magisk or equivalent)

Hotspot Guard lists devices connected to the Android Wi-Fi hotspot, assigns stable letter labels, and learns device hostnames from DHCP requests.

## Features

- Lists currently connected hotspot clients.
- Assigns stable labels (`A`, `B`, `C`...) based on saved MAC mappings.
- Learns hostnames advertised by clients through DHCP.
- Keeps learned hostnames in `~/.hotspot-guard/dhcp_names.json`.
- Allows custom names that take priority over discovered DHCP names.
- Preserves existing device data during installation.
- Optional live refresh.

## Install

Run this single command in Termux to download and install Hotspot Guard automatically:

```
mkdir -p "$HOME/tmp" && cd "$HOME/tmp" && curl -fL "https://github.com/slimanabumrahell/Hotspot-Guard/archive/refs/heads/main.zip" -o hg.zip && unzip -o hg.zip && cd Hotspot-Guard-main && bash install.sh && mkdir -p "$HOME/bin" && grep -qxF 'export PATH="$HOME/bin:$PATH"' "$HOME/.bashrc" 2>/dev/null || echo 'export PATH="$HOME/bin:$PATH"' >> "$HOME/.bashrc"; source "$HOME/.bashrc"
```

## Usage

```bash
hg
```

Live refresh:

```bash
hg -w
```

Set a custom name for a letter:

```bash
hg -n A My-Phone
```

Check the DHCP listener:

```bash
hg --listener
```

Stop the DHCP listener:

```bash
hg --stop-listener
```

## Data files

All data is stored in:

```text
~/.hotspot-guard/
```

| File | Purpose |
|---|---|
| `clients.json` | Stable letter-to-MAC mapping |
| `names.json` | User-defined device names |
| `dhcp_names.json` | Automatically learned DHCP hostnames |
| `dhcp_names.py` | DHCP hostname listener |
| `dhcp_monitor.log` | Listener diagnostics |

**Important:** The installer does not replace existing JSON databases.

## Notes

- A device name is learned only when the device sends a DHCP packet containing a hostname while the listener is active.
- Devices that do not advertise a hostname may remain `Unknown Device`.
- DHCP hostname reporting depends on the client device and its network settings.
- This release focuses on device discovery and naming. Blocking/unblocking is not included until the device-specific tethering firewall method is tested separately.
