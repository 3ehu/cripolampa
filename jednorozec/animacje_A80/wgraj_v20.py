"""Uploads firmware v20 (Magiczna iskra) and presets: backup -> OTA -> check effect IDs -> presets -> preset 6."""
import json, os, sys, time, uuid, urllib.request
# Usage: python wgraj_v20.py <lamp-address> [firmware.bin]
# or set environment variables from lampy.env.example: LAMPA_JEDNOROZEC_HOST, LAMPA_JEDNOROZEC_MAC (optional).
# Build the firmware yourself from firmware/ (see firmware/README.md); no prebuilt .bin files in the repo.
HERE = os.path.dirname(os.path.abspath(__file__))
HOST = sys.argv[1] if len(sys.argv) > 1 else os.environ.get("LAMPA_JEDNOROZEC_HOST")
if not HOST: sys.exit("Give the lamp address: python wgraj_v20.py <lamp-address> [firmware.bin]")
H = "http://" + HOST
FW = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "../../firmware/build/firmware.bin")
MAC = os.environ.get("LAMPA_JEDNOROZEC_MAC", "").lower().replace(":", "")
raw = lambda p: urllib.request.urlopen(H + p, timeout=10).read()
get = lambda p: json.loads(raw(p))
def state(o): urllib.request.urlopen(urllib.request.Request(H + "/json/state", json.dumps(o).encode(), {"Content-Type": "application/json"}), timeout=15).read()
def upload(url, field, name, data):
    b = uuid.uuid4().hex
    body = (f'--{b}\r\nContent-Disposition: form-data; name="{field}"; filename="{name}"\r\n'
            f'Content-Type: application/octet-stream\r\n\r\n').encode() + data + f"\r\n--{b}--\r\n".encode()
    return urllib.request.urlopen(urllib.request.Request(H + url, body, {"Content-Type": f"multipart/form-data; boundary={b}"}), timeout=120).read().decode("utf8", "replace")
info = get("/json/info"); assert not MAC or info["mac"] == MAC, "this is not the unicorn: " + info["name"]
print("before:", {k: get("/json/state")[k] for k in ("on", "ps", "bri")})
bak = os.path.join(HERE, "kopia_przed_iskra6"); os.makedirs(bak, exist_ok=True)
for p, n in (("/json/cfg", "cfg.json"), ("/presets.json", "presets.json")): open(os.path.join(bak, n), "wb").write(raw(p))
um = get("/json/cfg")["um"]
if "Magiczna iskra" not in get("/json/eff"):
    r = upload("/update", "update", "fw.bin", open(FW, "rb").read()); assert "Update successful" in r, r[-300:]
    time.sleep(22)
eff = get("/json/eff"); print({n: eff.index(n) for n in ("Wolny oddech", "Jednorozec Blends", "Magiczna iskra")})
assert (eff[171], eff[220], eff[221]) == ("Wolny oddech", "Jednorozec Blends", "Magiczna iskra"), "ID sie przesunely"
assert get("/json/cfg")["um"] == um, "ustawienia usermodow sie zmienily"
print(upload("/upload", "data", "/presets.json", open(os.path.join(HERE, "presets_start.json"), "rb").read()))
for ps in (6, 7, 3, 6):
    state({"on": True, "ps": ps}); time.sleep(3); d = get("/json/state")
    print(d["ps"], d["bri"], [(x["id"], x["fx"], x["bm"]) for x in d["seg"]])
print("fps", get("/json/info")["leds"]["fps"])
