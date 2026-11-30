#!/data/data/com.termux/files/usr/bin/python
import argparse, json, os, re, subprocess, sys, time
from pathlib import Path

STATE=Path.home()/".hotspot-guard"
MAP=STATE/"letters.json"
NAMES=STATE/"names.json"
COL={"cyan":"\033[96m","green":"\033[92m","yellow":"\033[93m","red":"\033[91m","bold":"\033[1m","reset":"\033[0m"}

def color(s,c): return COL[c]+s+COL["reset"]
def run_root(cmd):
    try:
        p=subprocess.run(["su","-c",cmd],capture_output=True,text=True,timeout=12)
        return p.returncode,p.stdout,p.stderr
    except Exception as e: return 1,"",str(e)

def load(path,default):
    try: return json.loads(path.read_text())
    except Exception: return default

def save(path,obj):
    STATE.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(obj,indent=2,ensure_ascii=False))
    try: os.chmod(path,0o600)
    except: pass

def letter(n):
    s=""
    n+=1
    while n:
        n,r=divmod(n-1,26)
        s=chr(65+r)+s
    return s

def parse_clients():
    # Read tethering client-information from Android's service dump.
    rc,out,err=run_root("dumpsys tethering")
    if rc or not out:
        print(color("Unable to read dumpsys tethering. Root permission may be missing.","red"))
        if err: print(err.strip())
        return None
    section=out.split("Client Information:",1)
    if len(section)<2:
        print(color("Client Information section was not found.","yellow"))
        return []
    info=section[1].split("\n    ",1)[0]
    # Parse each client entry: client: /IPv4 (xx:xx:xx:xx:xx:xx)
    macs=re.findall(r'client:\s*/?[\w:.%\-]+\s*\(([0-9a-fA-F]{2}(?::[0-9a-fA-F]{2}){5})\)',info)
    # fallback parsing: only the client marker lines in the section
    if not macs:
        macs=re.findall(r'client:\s*[^()\n]+\(([0-9a-fA-F]{2}(?::[0-9a-fA-F]{2}){5})\)',section[1])
    macs=list(dict.fromkeys(m.lower() for m in macs))
    return macs

def mapping_for(macs):
    old=load(MAP,{})
    # Keep letters stable for previously seen clients; assign next unused labels.
    reverse={mac:lab for lab,mac in old.items()}
    used=set(reverse.values())
    for mac in macs:
        if mac not in reverse:
            i=0
            while letter(i) in used: i+=1
            reverse[mac]=letter(i); used.add(letter(i))
    result={reverse[m]:m for m in macs}
    save(MAP,old | result)
    return result

def show():
    macs=parse_clients()
    if macs is None: return 1
    labels=mapping_for(macs)
    names=load(NAMES,{})
    ordered=sorted(labels.items(),key=lambda x:x[0])
    print("\n"+color(" HOTSPOT GUARD v0.2 ", "cyan"))
    print(color(f"Connected now: {len(macs)}","bold"))
    print("─"*27)
    if not ordered:
        print(color("No connected clients detected.","yellow"))
    for lab,mac in ordered:
        name=names.get(mac, f"Device {lab}")
        print(f" {color(lab,'green')}  {name}")
    print("─"*27)
    print("Commands: hg | hg -w | hg -n A \"name\" | hg -h\n")

def set_name(label,name):
    label=label.upper()
    mapping=load(MAP,{})
    if label not in mapping:
        print("Letter not found. Run hg to refresh first.")
        return 1
    names=load(NAMES,{})
    names[mapping[label]]=name[:40]
    save(NAMES,names)
    print(color(f"Saved name for {label}: {name[:40]}","green"))
    return 0

def watch(interval):
    try:
        while True:
            os.system("clear")
            show()
            time.sleep(max(2,interval))
    except KeyboardInterrupt:
        print("\nStopped.")

def main():
    p=argparse.ArgumentParser(prog="hg",description="Hotspot Guard: hotspot client display")
    p.add_argument("-w","--watch",action="store_true",help="auto-refresh list")
    p.add_argument("-n","--name",nargs=2,metavar=("LETTER","NAME"),help="set a friendly name")
    p.add_argument("--interval",type=int,default=3,help="refresh seconds (min 2)")
    a=p.parse_args()
    STATE.mkdir(parents=True,exist_ok=True)
    if a.name: return set_name(*a.name)
    if a.watch: watch(a.interval); return 0
    show(); return 0
if __name__=="__main__": sys.exit(main())
