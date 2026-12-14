"""Whole creeper figure (10 x 20, 148 LEDs): files for WLED and a LittleFS image.

Run: python przygotuj.py <littlefs_image_file.bin>
Needs: pillow, littlefs-python
Counterpart of ../glowa_test/przygotuj.py for the whole lamp.

LED order (looking at the front): start in the RIGHT foot at the bottom, vertical serpentine column by column
to the left through the feet and body (0-83), last column of the left foot -> right column of the head from the bottom,
serpentine to the left through the head (84-147).

Version 4 (2026-12-09): presets 1-9 animations (7 Tupanie/stomping, 8 Skradanie/sneaking, 9 Deszcz/rain), 10 playlist 1-9,
11 Stomping to the beat (microphone), 12 Falling asleep, 13 Falls asleep and turns off, 14 Off, 15 Strip test,
16 Next animation (2~10~), 17 On/off. TTP223 button on GPIO12 (type 3 = Pushbutton inverted):
short = 16, hold = brightness (WLED default), double = 17.

Version 2 (2026-12-09): no ledmap.json (the first version with a ledmap put the eyes at the bottom).
The order comes from native WLED panels, as in the successful head test: panel 0 = feet+body
(10 x 12, y=8), panel 1 = head (8 x 8, x=1), both: start bottom right, vertical, serpentine.
Missing matrix fields are described in /2d-gaps.json (-1 = no LED, 1 = LED). The script checks
that the result of the WLED algorithm (setUpMatrix) == ../model_creeper/ledmap.json.
"""
import json
import sys
from pathlib import Path

from littlefs import LittleFS
from PIL import Image, ImageSequence

HERE = Path(__file__).resolve().parent
SRC = HERE.parent / "animacje" / "wled_gif"
LEDMAP = HERE.parent / "model_creeper" / "ledmap.json"
OUT = HERE / "wled"
PIN = 4
W, H, N = 10, 20, 148
MA = 4500                      # 5 V 6 A supply, limit from the model README
BRI = 100

ANIMS = [  # preset no., file, name, time in playlist 10 [0.1 s] (0 = not in the playlist)
    # 1-10 is the "next animation" cycle (short TTP223 touch), that is why the strip test is on 15
    (1, "wybuch", "Wybuch", 90),
    (2, "mruganie", "Mruganie", 80),
    (3, "naladowany", "Naladowany", 80),
    (4, "syczenie", "Syczenie", 60),
    (5, "tekstura", "Tekstura", 60),
    (6, "oddychanie", "Oddychanie", 100),
    (7, "tupanie", "Tupanie", 80),
    (8, "skradanie", "Skradanie", 80),
    (9, "deszcz", "Deszcz", 60),
    (12, "zasypianie", "Zasypianie (petla)", 0),
    (15, "test_tasmy", "Test tasmy", 0),
]
BTN_PIN = 12                   # TTP223 I/O -> GPIO12 (active high)
FX_IMAGE, FX_PIXELWAVE = 53, 129          # WLED effect numbers (FX.h)

EYES = [(x, y) for x in (2, 3, 6, 7) for y in (2, 3)]      # in the 10 x 20 whole-figure frame


def eyes_off(im, name, t):
    """Dark eyes fully off (contrast), as in the head test.
    Eyelid in the blink, explosion effects and the strip test stay."""
    if name in ("test_tasmy", "skradanie", "zasypianie", "zasypianie_noc") or (name == "wybuch" and 3600 <= t < 7300):
        return
    for p in EYES:
        if name == "mruganie" and max(im.getpixel(p)) > 100:
            continue
        im.putpixel(p, (0, 0, 0))


def copy_gif(src, dst):
    frames, durs = [], []
    for f in ImageSequence.Iterator(Image.open(src)):
        durs.append(f.info.get("duration", 50))
        im = f.convert("RGB")
        assert im.size == (W, H), im.size
        eyes_off(im, src.stem, sum(durs[:-1]))
        frames.append(im)
    frames = [f.quantize(64, dither=Image.Dither.NONE) for f in frames]
    frames[0].save(dst, save_all=True, append_images=frames[1:], duration=durs,
                   loop=0, optimize=False, disposal=1)
    g = Image.open(dst)
    print(dst.name, g.size, g.n_frames, "frames", sum(durs), "ms", dst.stat().st_size, "B")


PANELS = [  # panel order = order on the strip
    {"b": True, "r": True, "v": True, "s": True, "x": 0, "y": 8, "h": 12, "w": 10},   # feet + body
    {"b": True, "r": True, "v": True, "s": True, "x": 1, "y": 0, "h": 8, "w": 8},     # head
]


def simulate(gaps):
    """Port of WLED setUpMatrix() (FX_2Dfcn.cpp): matrix -> LED number."""
    tab, pix = [-1] * (W * H), 0
    for p in PANELS:
        h, v = (p["h"], p["w"]) if p["v"] else (p["w"], p["h"])
        for j in range(v):
            for i in range(h):
                y = v - j - 1 if (p["r"] if p["v"] else p["b"]) else j
                x = h - i - 1 if (p["b"] if p["v"] else p["r"]) else i
                x = h - x - 1 if p["s"] and j % 2 else x
                idx = (p["y"] + (x if p["v"] else y)) * W + p["x"] + (y if p["v"] else x)
                if gaps[idx] > 0:
                    tab[idx] = pix
                if gaps[idx] >= 0:
                    pix += 1
    return tab


def main(img):
    OUT.mkdir(exist_ok=True)
    lm = json.loads(LEDMAP.read_text())
    assert lm["width"] == W and lm["height"] == H
    assert sorted(v for v in lm["map"] if v >= 0) == list(range(N))
    gaps = [1 if v >= 0 else -1 for v in lm["map"]]
    assert simulate(gaps) == lm["map"], "panele + gaps != ledmap.json"
    (OUT / "ledmap.json").unlink(missing_ok=True)
    (OUT / "2d-gaps.json").write_text(json.dumps(gaps))
    presets = {"0": {}}
    seg_img = lambda name: {"id": 0, "start": 0, "stop": W, "startY": 0, "stopY": H,
                            "n": f"{name}.gif", "on": True, "bri": 255, "fx": FX_IMAGE,
                            "sx": 128, "ix": 0, "sel": True}
    for ps, name, title, _ in ANIMS:
        copy_gif(SRC / f"{name}.gif", OUT / f"{name}.gif")
        presets[str(ps)] = {"on": True, "bri": BRI, "transition": 0, "mainseg": 0, "n": title,
                            "seg": [seg_img(name)]}
    # 13: stomping to the music (AudioReactive + INMP441). Background: tekstura.gif, on the feet
    # Pixelwave (flash depending on volume), each foot as its own segment on top.
    foot = lambda i, x0, n: {"id": i, "start": x0, "stop": x0 + 3, "startY": 17, "stopY": 20,
                             "n": n, "on": True, "bri": 255, "fx": FX_PIXELWAVE, "sx": 200,
                             "ix": 160, "pal": 0, "m12": 1, "sel": False,
                             "col": [[160, 255, 120], [0, 40, 0], [0, 0, 0]]}
    presets["11"] = {"on": True, "bri": BRI, "transition": 0, "mainseg": 0,
                     "n": "Tupanie w rytm (mikrofon)",
                     "seg": [seg_img("tekstura"), foot(1, 0, "stopa L"), foot(2, 7, "stopa P")]}
    # 14: falls asleep once (10 s) and turns the lamp off (preset 15)
    presets["13"] = {"on": True, "n": "Zasypianie i wylacz",
                     "playlist": {"ps": [12], "dur": [130], "transition": [0],
                                  "repeat": 1, "end": 14, "r": 0}}
    presets["14"] = {"on": False, "n": "Wylacz"}
    # touch button: short = next animation (1-10), double = on/off,
    # hold = brightness up/down (WLED default action, macro 0)
    presets["16"] = {"n": "Nastepna animacja", "ps": "2~10~"}
    presets["17"] = {"n": "Wl/wyl", "on": "t"}
    show = [a for a in ANIMS if a[3] > 0]
    presets["10"] = {
        "on": True, "n": "Pokaz wszystkich",
        "playlist": {"ps": [a[0] for a in show], "dur": [a[3] for a in show],
                     "transition": [0] * len(show), "repeat": 0, "end": 0, "r": 0},
    }
    cfg = {
        "rev": [1, 0],
        "id": {"mdns": "creeper", "name": "Creeper"},
        "hw": {"led": {
            "total": N, "maxpwr": MA,
            "matrix": {"mpc": len(PANELS), "panels": PANELS},
            "ins": [{"start": 0, "len": N, "pin": [PIN], "order": 0, "rev": False,
                     "skip": 0, "type": 22, "ref": False, "rgbwm": 0, "freq": 0,
                     "maxpwr": MA, "ledma": 55}]},
               "btn": {"pull": False, "tt": 32, "mqtt": False,
                       "ins": [{"type": 3, "pin": [BTN_PIN], "macros": [16, 0, 17]}]}},
        "def": {"ps": 10, "on": True, "bri": BRI},
    }
    (OUT / "presets.json").write_text(json.dumps(presets))
    (OUT / "cfg.json").write_text(json.dumps(cfg))

    fs = LittleFS(block_size=4096, block_count=0xF0000 // 4096, name_max=64,
                  disk_version=0x00020000)
    for p in sorted(OUT.iterdir()):
        with fs.open("/" + p.name, "wb") as f:
            f.write(p.read_bytes())
    print(fs.listdir("/"))
    Path(img).write_bytes(fs.context.buffer)


if __name__ == "__main__":
    main(sys.argv[1])
