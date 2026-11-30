#!/data/data/com.termux/files/usr/bin/python
# DHCP hostname listener for Hotspot Guard.
# Requires root access and /system/bin/tcpdump (or tcpdump in PATH).

import json
import os
import re
import signal
import shutil
import subprocess
import sys
from pathlib import Path

STATE = Path.home() / ".hotspot-guard"
DB = STATE / "dhcp_names.json"
PIDFILE = STATE / "dhcp_monitor.pid"

running = True
tcp = None

def log(message):
    print(message, flush=True)

def stop_handler(signum, frame):
    global running
    running = False
    if tcp is not None and tcp.poll() is None:
        try:
            tcp.terminate()
        except Exception:
            pass

signal.signal(signal.SIGTERM, stop_handler)
signal.signal(signal.SIGINT, stop_handler)

def save_db(data):
    tmp = DB.with_suffix(".tmp")
    tmp.write_text(
        json.dumps(data, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    os.replace(tmp, DB)
    try:
        os.chmod(DB, 0o600)
    except OSError:
        pass

def main():
    global tcp
    STATE.mkdir(parents=True, exist_ok=True)

    tcpdump = shutil.which("tcpdump") or "/system/bin/tcpdump"
    if not Path(tcpdump).exists():
        log("ERROR: tcpdump was not found.")
        return 2

    try:
        data = json.loads(DB.read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            data = {}
    except Exception:
        data = {}

    PIDFILE.write_text(str(os.getpid()), encoding="ascii")
    try:
        os.chmod(PIDFILE, 0o600)
    except OSError:
        pass

    command = f'{tcpdump} -i ap0 -nn -vvv -l "udp port 67 or 68"'
    log("DHCP listener started on ap0.")

    try:
        tcp = subprocess.Popen(
            ["su", "-c", command],
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            bufsize=1,
        )

        current_mac = None
        for line in tcp.stdout:
            if not running:
                break

            mac_match = re.search(r"Request from ([0-9a-fA-F:]{17})", line)
            if mac_match:
                current_mac = mac_match.group(1).lower()
                continue

            host_match = re.search(
                r'Hostname \(12\), length \d+:\s*"([^"]*)"', line
            )
            if host_match and current_mac:
                hostname = host_match.group(1).strip()
                if hostname and len(hostname) <= 64:
                    if data.get(current_mac) != hostname:
                        data[current_mac] = hostname
                        save_db(data)
                        log(f"Saved DHCP hostname for {current_mac}: {hostname}")
                current_mac = None

        return_code = tcp.poll()
        if running and return_code not in (None, 0):
            log(f"tcpdump exited with status {return_code}.")
    except Exception as exc:
        log(f"ERROR: {exc}")
        return 1
    finally:
        if tcp is not None and tcp.poll() is None:
            try:
                tcp.terminate()
                tcp.wait(timeout=2)
            except Exception:
                try:
                    tcp.kill()
                except Exception:
                    pass
        try:
            if PIDFILE.exists() and PIDFILE.read_text().strip() == str(os.getpid()):
                PIDFILE.unlink()
        except Exception:
            pass

    return 0

if __name__ == "__main__":
    sys.exit(main())
