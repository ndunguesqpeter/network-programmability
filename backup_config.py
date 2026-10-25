import os
import sys
from datetime import datetime
from pathlib import Path

from paramiko import Transport
from netmiko import ConnectHandler

# Lab-only: re-enable SHA-1 key exchange that the old IOSv switches still use
WANTED = "diffie-hellman-group14-sha1"
if WANTED not in Transport._kex_info:
    try:
        from paramiko.kex_group14 import KexGroup14
        Transport._kex_info[WANTED] = KexGroup14
    except ImportError:
        pass
if WANTED in Transport._kex_info and WANTED not in Transport._preferred_kex:
    Transport._preferred_kex = tuple(Transport._preferred_kex) + (WANTED,)

DEVICES = {
    "S1": "192.168.50.83",
    "S2": "192.168.50.84",
}

user = os.environ["LAB_USER"]
password = os.environ["LAB_PASS"]

out_dir = Path("backups")
out_dir.mkdir(exist_ok=True)
stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
failed = []

for name, ip in DEVICES.items():
    try:
        with ConnectHandler(device_type="cisco_ios", host=ip,
                            username=user, password=password, timeout=20) as conn:
            config = conn.send_command("show running-config")
        (out_dir / f"{name}_{stamp}.cfg").write_text(config)
        print(f"[OK]   {name} ({ip}) saved")
    except Exception as e:
        print(f"[FAIL] {name} ({ip}): {e}")
        failed.append(name)

sys.exit(1 if failed else 0)