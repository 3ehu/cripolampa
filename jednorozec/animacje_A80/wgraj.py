"""Uploads to the unicorn A80 over the network: config, LED map and start presets.
Usage: python wgraj.py <ip>   (WLED must already be on Wi-Fi)"""
import sys, os, json, time, urllib.request, uuid

HERE = os.path.dirname(os.path.abspath(__file__))
IP = sys.argv[1]
BASE = f"http://{IP}"

def get(path):
    return urllib.request.urlopen(BASE + path, timeout=10).read()

def post_json(path, obj):
    req = urllib.request.Request(BASE + path, data=json.dumps(obj).encode(),
                                 headers={"Content-Type": "application/json"})
    return urllib.request.urlopen(req, timeout=15).read()

def upload(local, remote):
    b = uuid.uuid4().hex
    data = open(os.path.join(HERE, local), "rb").read()
    body = (f"--{b}\r\nContent-Disposition: form-data; name=\"data\"; filename=\"{remote}\"\r\n"
            f"Content-Type: application/json\r\n\r\n").encode() + data + f"\r\n--{b}--\r\n".encode()
    req = urllib.request.Request(BASE + "/upload", data=body,
                                 headers={"Content-Type": f"multipart/form-data; boundary={b}"})
    r = urllib.request.urlopen(req, timeout=20).read()
    print("upload", remote, len(data), "B", r[:60])

os.makedirs(os.path.join(HERE, "kopia_przed_wgraniem"), exist_ok=True)
for p in ("/json/cfg", "/presets.json"):
    try:
        open(os.path.join(HERE, "kopia_przed_wgraniem", p.strip("/").replace("/", "_")), "wb").write(get(p))
    except Exception as e:
        print("backup", p, e)

upload("ledmap.json", "/ledmap.json")
upload("ledmap1.json", "/ledmap1.json")
upload("ledmap2.json", "/ledmap2.json")
upload("ledmap3.json", "/ledmap3.json")
upload("presets_start.json", "/presets.json")
print("cfg", post_json("/json/cfg", json.load(open(os.path.join(HERE, "cfg_jednorozec_patch.json"))))[:80])
time.sleep(1)
print("reboot", post_json("/json/state", {"rb": True})[:40])
