"""Test of the creeper head alone (8 x 8, 64 LEDs): files for WLED and a LittleFS image.

Run: python przygotuj.py <littlefs_image_file.bin>
Needs: pillow, littlefs-python
The head is cut out of the whole-figure GIFs (columns 1-8, rows 0-7).
LED order: start at the RIGHT bottom (from the front), vertical serpentine. Different from the whole-figure ledmap.json (there: left bottom).
"""
import json
import sys
from pathlib import Path

from littlefs import LittleFS
from PIL import Image, ImageSequence

HERE = Path(__file__).resolve().parent
SRC = HERE.parent / "animacje" / "wled_gif"
OUT = HERE / "wled"
PIN, N = 4, 8
MA = 800                       # current limit during the test
BRI = 100

ANIMS = [  # file, name, playlist time [0.1 s]
    ("wybuch", "Wybuch", 90),
    ("mruganie", "Mruganie", 80),
    ("naladowany", "Naladowany", 80),
    ("syczenie", "Syczenie", 60),
    ("tekstura", "Tekstura", 60),
    ("oddychanie", "Oddychanie", 100),
]


EYES = [(x, y) for x in (1, 2, 5, 6) for y in (2, 3)]      # in the 8 x 8 head frame


def eyes_off(im, name, t):
    """Dark eyes fully off (contrast). Eyelid in the blink and explosion effects stay."""
    if name == "wybuch" and 3600 <= t < 7300:
        return
    for p in EYES:
        if name == "mruganie" and max(im.getpixel(p)) > 100:
            continue
        im.putpixel(p, (0, 0, 0))


def crop_gif(src, dst):
    frames, durs = [], []
    for f in ImageSequence.Iterator(Image.open(src)):
        durs.append(f.info.get("duration", 50))
        im = f.convert("RGB").crop((1, 0, 9, 8))
        eyes_off(im, src.stem, sum(durs[:-1]))
        frames.append(im)
    frames = [f.quantize(64, dither=Image.Dither.NONE) for f in frames]
    frames[0].save(dst, save_all=True, append_images=frames[1:], duration=durs,
                   loop=0, optimize=False, disposal=1)
    g = Image.open(dst)
    print(dst.name, g.size, g.n_frames, "frames", sum(durs), "ms", dst.stat().st_size, "B")


def main(img):
    OUT.mkdir(exist_ok=True)
    presets = {"0": {}}
    for i, (name, title, _) in enumerate(ANIMS, 1):
        crop_gif(SRC / f"{name}.gif", OUT / f"{name}.gif")
        presets[str(i)] = {
            "on": True, "bri": BRI, "transition": 0, "mainseg": 0, "n": title,
            "seg": [{"id": 0, "start": 0, "stop": N, "startY": 0, "stopY": N,
                     "n": f"{name}.gif", "on": True, "bri": 255, "fx": 53,
                     "sx": 128, "ix": 0, "sel": True}],
        }
    presets["10"] = {
        "on": True, "n": "Pokaz wszystkich",
        "playlist": {"ps": list(range(1, len(ANIMS) + 1)), "dur": [a[2] for a in ANIMS],
                     "transition": [0] * len(ANIMS), "repeat": 0, "end": 0, "r": 0},
    }
    cfg = {
        "rev": [1, 0],
        "id": {"mdns": "creeper", "name": "Creeper"},
        "hw": {"led": {
            "total": N * N, "maxpwr": MA,
            "matrix": {"mpc": 1, "panels": [
                {"b": True, "r": True, "v": True, "s": True, "x": 0, "y": 0, "h": N, "w": N}]},
            "ins": [{"start": 0, "len": N * N, "pin": [PIN], "order": 0, "rev": False,
                     "skip": 0, "type": 22, "ref": False, "rgbwm": 0, "freq": 0,
                     "maxpwr": MA, "ledma": 55}]}},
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
