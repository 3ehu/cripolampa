"""Cala postac creepera (10 x 20, 148 diod): pliki dla WLED i obraz LittleFS.

Uruchomienie: python przygotuj.py <plik_obrazu_littlefs.bin>
Wymaga: pillow, littlefs-python
Odpowiednik ../glowa_test/przygotuj.py dla calej lampy.

Kolejnosc diod (patrzac na front): start w PRAWEJ stopie na dole, pionowa serpentyna kolumnami
w lewo przez stopy i tulow (0-83), ostatnia kolumna lewej stopy -> prawa kolumna glowy od dolu,
serpentyna w lewo przez glowe (84-147).

Wersja 4 (9.12.2026): presety 1-9 animacje (7 Tupanie, 8 Skradanie, 9 Deszcz), 10 playlista 1-9,
11 Tupanie w rytm (mikrofon), 12 Zasypianie, 13 Zasypia i gasnie, 14 Wylacz, 15 Test tasmy,
16 Nastepna animacja (2~10~), 17 Wl/wyl. Przycisk TTP223 na GPIO12 (typ 3 = Pushbutton inverted):
krotko = 16, przytrzymanie = jasnosc (domyslne WLED), podwojnie = 17.

Wersja 2 (9.12.2026): bez ledmap.json (pierwsza wersja z ledmap dawala oczy na dole).
Kolejnosc robia natywne panele WLED, jak w udanym tescie glowy: panel 0 = stopy+tulow
(10 x 12, y=8), panel 1 = glowa (8 x 8, x=1), oba: start prawy dol, pionowo, serpentyna.
Brakujace pola macierzy opisuje /2d-gaps.json (-1 = brak diody, 1 = dioda). Skrypt sprawdza,
ze wynik algorytmu WLED (setUpMatrix) == ../model_creeper/ledmap.json.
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
MA = 4500                      # zasilacz 5 V 6 A, limit z README modelu
BRI = 100

ANIMS = [  # nr presetu, plik, nazwa, czas w playliscie 10 [0,1 s] (0 = poza playlista)
    # 1-10 to cykl "nastepna animacja" (krotki dotyk TTP223), dlatego test tasmy jest na 15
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
BTN_PIN = 12                   # TTP223 I/O -> GPIO12 (aktywny stan wysoki)
FX_IMAGE, FX_PIXELWAVE = 53, 129          # numery efektow WLED (FX.h)

EYES = [(x, y) for x in (2, 3, 6, 7) for y in (2, 3)]      # w ukladzie calej postaci 10 x 20


def eyes_off(im, name, t):
    """Ciemne oczy calkiem zgaszone (kontrast), jak w tescie glowy.
    Powieka w mruganiu, efekty wybuchu i test tasmy zostaja."""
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
    print(dst.name, g.size, g.n_frames, "klatek", sum(durs), "ms", dst.stat().st_size, "B")


PANELS = [  # kolejnosc paneli = kolejnosc na tasmie
    {"b": True, "r": True, "v": True, "s": True, "x": 0, "y": 8, "h": 12, "w": 10},   # stopy + tulow
    {"b": True, "r": True, "v": True, "s": True, "x": 1, "y": 0, "h": 8, "w": 8},     # glowa
]


def simulate(gaps):
    """Przepisany setUpMatrix() z WLED (FX_2Dfcn.cpp): macierz -> numer diody."""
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
    # 13: tupanie w rytm muzyki (AudioReactive + INMP441). Tlo: tekstura.gif, na stopach
    # Pixelwave (blysk zalezny od glosnosci), kazda stopa osobnym segmentem na wierzchu.
    foot = lambda i, x0, n: {"id": i, "start": x0, "stop": x0 + 3, "startY": 17, "stopY": 20,
                             "n": n, "on": True, "bri": 255, "fx": FX_PIXELWAVE, "sx": 200,
                             "ix": 160, "pal": 0, "m12": 1, "sel": False,
                             "col": [[160, 255, 120], [0, 40, 0], [0, 0, 0]]}
    presets["11"] = {"on": True, "bri": BRI, "transition": 0, "mainseg": 0,
                     "n": "Tupanie w rytm (mikrofon)",
                     "seg": [seg_img("tekstura"), foot(1, 0, "stopa L"), foot(2, 7, "stopa P")]}
    # 14: zasypia raz (10 s) i wylacza lampe (preset 15)
    presets["13"] = {"on": True, "n": "Zasypianie i wylacz",
                     "playlist": {"ps": [12], "dur": [130], "transition": [0],
                                  "repeat": 1, "end": 14, "r": 0}}
    presets["14"] = {"on": False, "n": "Wylacz"}
    # przycisk dotykowy: krotko = nastepna animacja (1-10), podwojnie = wl/wyl,
    # przytrzymanie = jasnosc w gore/w dol (domyslna akcja WLED, makro 0)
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
