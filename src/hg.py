#!/data/data/com.termux/files/usr/bin/python
import argparse
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

STATE = Path.home() / ".hotspot-guard"
MAP_FILE = STATE / "clients.json"
NAMES_FILE = STATE / "names.json"

C = {
    "cyan": "\033[96m", "green": "\033[92m", "yellow": "\033[93m",
    "red": "\033[91m", "dim": "\033[2m", "bold": "\033[1m",
    "reset": "\033[0m",
}

def paint(text, color):
    return C[color] + text + C["reset"]

def root_dump():
    try:
        p = subprocess.run(
            ["su", "-c", "dumpsys tethering"],
            capture_output=True, text=True, timeout=15
        )
        if p.returncode != 0 or not p.stdout:
            return None, (p.stderr.strip() or "Root command failed.")
        return p.stdout, None
    except Exception as exc:
        return None, str(exc)

def read_json(path, default):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return default

def write_json(path, data):
    STATE.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    try:
        os.chmod(path, 0o600)
    except OSError:
        pass

def parse_clients():
    dump, error = root_dump()
    if error:
        print(paint("Cannot read Android tethering information.", "red"))
        print(error)
        return None

    # Only parse the Client Information area, not the historical log.
    marker = "Client Information:"
    pos = dump.find(marker)
    if pos < 0:
        print(paint("Android did not expose a Client Information section.", "yellow"))
        return []

    section = dump[pos + len(marker):]
    # Stop at the next top-level section if one exists.
    section = section.split("\n    202", 1)[0]
    found = re.findall(
        r"client:\s*/?[^()\s]+\s*\(([0-9a-fA-F]{2}(?::[0-9a-fA-F]{2}){5})\)",
        section
    )
    # Deduplicate in case Android reports the same client more than once.
    return list(dict.fromkeys(mac.lower() for mac in found))

def letter(index):
    result = ""
    index += 1
    while index:
        index, rem = divmod(index - 1, 26)
        result = chr(65 + rem) + result
    return result

def active_labels(macs):
    saved = read_json(MAP_FILE, {})
    reverse = {mac: label for label, mac in saved.items()}
    used = set(reverse.values())
    for mac in macs:
        if mac not in reverse:
            n = 0
            while letter(n) in used:
                n += 1
            reverse[mac] = letter(n)
            used.add(letter(n))
    # Persist labels, including disconnected devices, so letters remain stable.
    write_json(MAP_FILE, {label: mac for mac, label in reverse.items()})
    return {reverse[mac]: mac for mac in macs}

def show():
    clients = parse_clients()
    if clients is None:
        return 1

    labels = active_labels(clients)
    names = read_json(NAMES_FILE, {})
    print()
    print(paint("  HOTSPOT GUARD  v0.3", "cyan"))
    print(paint(f"  Connected now: {len(labels)}", "bold"))
    print(paint("  " + "─" * 25, "dim"))

    if not labels:
        print(paint("  No connected devices.", "yellow"))
        print(paint("  Connect a device, then run hg.", "dim"))
    else:
        for label, mac in sorted(labels.items()):
            friendly = names.get(mac, f"Device {label}")
            print(f"  {paint(label, 'green')}  {friendly}")

    print(paint("  " + "─" * 25, "dim"))
    print("  Commands: hg | hg -w | hg -n A \"name\"")
    print()
    return 0

def rename(label, friendly):
    label = label.upper()
    saved = read_json(MAP_FILE, {})
    if label not in saved:
        print(paint(f"Unknown letter {label}. Run hg first.", "yellow"))
        return 1
    names = read_json(NAMES_FILE, {})
    names[saved[label]] = friendly[:40]
    write_json(NAMES_FILE, names)
    print(paint(f"Name saved for {label}.", "green"))
    return 0

def watch(interval):
    try:
        while True:
            os.system("clear")
            show()
            time.sleep(max(2, interval))
    except KeyboardInterrupt:
        print("\nStopped.")
    return 0

def main():
    parser = argparse.ArgumentParser(
        prog="hg",
        description="Hotspot Guard — simple connected-device monitor"
    )
    parser.add_argument("-w", "--watch", action="store_true",
                        help="refresh the list continuously")
    parser.add_argument("-n", "--name", nargs=2, metavar=("LETTER", "NAME"),
                        help="set a friendly name for a saved letter")
    parser.add_argument("--interval", type=int, default=3,
                        help="refresh interval in seconds (minimum 2)")
    args = parser.parse_args()

    STATE.mkdir(parents=True, exist_ok=True)
    if args.name:
        return rename(*args.name)
    if args.watch:
        return watch(args.interval)
    return show()

if __name__ == "__main__":
    sys.exit(main())
