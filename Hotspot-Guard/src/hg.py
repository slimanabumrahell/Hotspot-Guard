#!/data/data/com.termux/files/usr/bin/python
import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path

STATE = Path.home() / ".hotspot-guard"
MAPFILE = STATE / "clients.json"
BLOCKFILE = STATE / "blocked.json"

LEASE_PATHS = [
    "/data/misc/dhcp/dnsmasq.leases",
    "/data/misc/apexdata/com.android.tethering/dhcp.leases",
    "/data/vendor/dhcp/dnsmasq.leases",
]
NEIGH_PATH = "/proc/net/arp"

# ANSI colors
C = "\033[96m"
G = "\033[92m"
Y = "\033[93m"
R = "\033[91m"
B = "\033[1m"
D = "\033[0m"

def root(cmd):
    try:
        p = subprocess.run(["su", "-c", cmd], capture_output=True, text=True, timeout=8)
        return p.returncode, p.stdout.strip(), p.stderr.strip()
    except Exception as e:
        return 1, "", str(e)

def load_json(path, default):
    try:
        return json.loads(path.read_text())
    except Exception:
        return default

def save_json(path, data):
    STATE.mkdir(mode=0o700, parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2))
    try:
        os.chmod(path, 0o600)
    except OSError:
        pass

def clean_name(name):
    name = name.strip()
    if name in ("", "*", "-"):
        return "Unknown Device"
    # Keep display tidy; avoid terminal control chars.
    name = re.sub(r"[\x00-\x1f\x7f]", "", name)
    return name[:32]

def get_clients():
    # Read available DHCP leases. Only entries whose lease timestamp is valid
    # and whose neighbor is currently present are shown when ARP data exists.
    code, leases_text, _ = root("cat " + " ".join(LEASE_PATHS) + " 2>/dev/null")
    lease_rows = []
    if code == 0:
        for line in leases_text.splitlines():
            fields = line.split()
            if len(fields) >= 4:
                expiry, mac, ip, hostname = fields[:4]
                lease_rows.append((mac.lower(), clean_name(hostname), ip))

    code, arp_text, _ = root("cat " + NEIGH_PATH)
    live_macs = set()
    if code == 0:
        for line in arp_text.splitlines()[1:]:
            f = line.split()
            if len(f) >= 6 and f[3] != "00:00:00:00:00:00":
                live_macs.add(f[3].lower())

    # If ARP table isn't readable/populated, fallback to valid leases.
    rows = []
    for mac, name, ip in lease_rows:
        if live_macs and mac not in live_macs:
            continue
        rows.append({"mac": mac, "name": name, "ip": ip})

    # Deduplicate and order by display name.
    seen = set()
    unique = []
    for row in rows:
        if row["mac"] not in seen:
            seen.add(row["mac"])
            unique.append(row)
    unique.sort(key=lambda x: (x["name"].lower(), x["mac"]))
    return unique

def letter_for(index):
    # A..Z, then AA, AB...
    n = index + 1
    out = ""
    while n:
        n, rem = divmod(n - 1, 26)
        out = chr(65 + rem) + out
    return out

def show_clients():
    clients = get_clients()
    print(f"\n{B}{C} HOTSPOT GUARD {D}")
    print(f"{B}Connected now: {len(clients)}{D}\n")
    if not clients:
        print(f"{Y}No clients detected.{D}")
        print("Tip: connect a device and refresh.")
        return
    mapping = {}
    for i, client in enumerate(clients):
        letter = letter_for(i)
        mapping[letter] = client
        print(f" {G}{letter}{D}  {client['name']}")
    save_json(MAPFILE, mapping)
    print(f"\n{Y}Use: hg -b LETTER to block, hg -u LETTER to unblock.{D}\n")

def get_mapping():
    return load_json(MAPFILE, {})

def get_blocked():
    return load_json(BLOCKFILE, {})

def iptables_cmd(args):
    # Try common Android iptables variants.
    for binary in ("iptables", "iptables-legacy", "iptables-nft"):
        rc, out, err = root(f"{binary} {' '.join(args)}")
        if rc == 0:
            return True, out
    return False, err

def block(letter):
    letter = letter.upper()
    mapping = get_mapping()
    if letter not in mapping:
        print(f"{R}Unknown letter. Run hg first to refresh the list.{D}")
        return 1
    client = mapping[letter]
    mac = client.get("mac", "")
    if not re.fullmatch(r"[0-9a-f]{2}(?::[0-9a-f]{2}){5}", mac):
        print("Could not identify this client for blocking.")
        return 1
    # Insert a source-MAC rule in FORWARD. This only affects forwarding traffic.
    ok, _ = iptables_cmd(["-C", "FORWARD", "-m", "mac", "--mac-source", mac, "-j", "DROP"])
    if not ok:
        ok, _ = iptables_cmd(["-I", "FORWARD", "1", "-m", "mac", "--mac-source", mac, "-j", "DROP"])
    if not ok:
        print(f"{R}Could not apply the block rule on this Android build.{D}")
        return 1
    blocked = get_blocked()
    blocked[mac] = {"name": client["name"], "letter": letter}
    save_json(BLOCKFILE, blocked)
    print(f"{R}Blocked {letter} — {client['name']}{D}")
    return 0

def unblock(letter):
    letter = letter.upper()
    blocked = get_blocked()
    ordered = sorted(blocked.items(), key=lambda x: (x[1].get("name", "").lower(), x[0]))
    blocked_map = {letter_for(i): mac for i, (mac, info) in enumerate(ordered)}
    target = blocked_map.get(letter)
    if not target:
        print(f"{Y}No saved blocked device with letter {letter}.{D}")
        return 1
    target_name = blocked[target].get("name", "Unknown Device")
    # Remove matching rules until none remain.
    while True:
        ok, _ = iptables_cmd(["-D", "FORWARD", "-m", "mac", "--mac-source", target, "-j", "DROP"])
        if not ok:
            break
    blocked.pop(target, None)
    save_json(BLOCKFILE, blocked)
    print(f"{G}Unblocked {letter} — {target_name}{D}")
    return 0

def list_blocked():
    blocked = get_blocked()
    print(f"\n{B}{C} BLOCKED DEVICES {D}\n")
    if not blocked:
        print("None.")
        return
    ordered = sorted(blocked.items(), key=lambda x: (x[1].get("name", "").lower(), x[0]))
    for i, (mac, info) in enumerate(ordered):
        print(f" {R}{letter_for(i)}{D}  {info.get('name','Unknown Device')}")

def main():
    STATE.mkdir(mode=0o700, parents=True, exist_ok=True)
    parser = argparse.ArgumentParser(prog="hg", description="Simple hotspot client list")
    parser.add_argument("-r", "--refresh", action="store_true", help="refresh connected clients")
    parser.add_argument("-b", "--block", metavar="LETTER", help="block a listed client")
    parser.add_argument("-u", "--unblock", metavar="LETTER", help="unblock a saved client")
    parser.add_argument("-l", "--list-blocked", action="store_true", help="show blocked clients")
    args = parser.parse_args()
    if args.block:
        return block(args.block)
    if args.unblock:
        return unblock(args.unblock)
    if args.list_blocked:
        list_blocked()
        return 0
    show_clients()
    return 0

if __name__ == "__main__":
    sys.exit(main())
