"""Wgranie GIF-ow i presets.json na lampe przez Wi-Fi (bez ruszania cfg.json, Wi-Fi zostaje).

Uruchomienie: python wgraj_siec.py <adres-lampy>   (np. creeper.local albo 192.168.1.50)
Najpierw: python przygotuj.py littlefs_postac.bin  (buduje folder wled/)
"""
import sys, json, time, urllib.request, uuid
from pathlib import Path

OUT = Path(__file__).resolve().parent / "wled"
ip = sys.argv[1]

def upload(p):
    b = uuid.uuid4().hex
    body = (f"--{b}\r\nContent-Disposition: form-data; name=\"data\"; filename=\"/{p.name}\"\r\n"
            f"Content-Type: application/octet-stream\r\n\r\n").encode() + p.read_bytes() + f"\r\n--{b}--\r\n".encode()
    r = urllib.request.Request(f"http://{ip}/upload", body, {"Content-Type": f"multipart/form-data; boundary={b}"})
    print(p.name, urllib.request.urlopen(r, timeout=30).status)

for p in sorted(OUT.glob("*.gif")) + [OUT / "presets.json", OUT / "2d-gaps.json"]:
    upload(p)
r = urllib.request.Request(f"http://{ip}/json/state", json.dumps({"rb": True}).encode(),
                           {"Content-Type": "application/json"})
urllib.request.urlopen(r, timeout=10); print("restart...")
time.sleep(15)
print(json.load(urllib.request.urlopen(f"http://{ip}/json/info", timeout=10))["leds"])
r = urllib.request.Request(f"http://{ip}/json/state", json.dumps({"ps": 10}).encode(),
                           {"Content-Type": "application/json"})
urllib.request.urlopen(r, timeout=10); print("playlista 10 wlaczona")
