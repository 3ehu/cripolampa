"""Draws the tutorial figures (docs/tutorial/img/*.png) from the model data.

LED order comes from the ledmap.json files, insert positions from _parts.json, colours from the
animation generators, so the figures follow the models. Labels are written in Polish here; --en
takes the English ones from figures_en.py and saves to docs/tutorial/img/en/.

Run: python docs/tutorial/figures.py [--en] [hero two_colour ...]   (needs pillow, numpy, shapely and Chrome/Chromium)
Set CHROME=/path/to/chrome if it is not found automatically.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from shapely.geometry import box
from shapely.ops import unary_union

from figures_en import FILES, translate

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
ENGLISH = "--en" in sys.argv
IMG = HERE / "img" / "en" if ENGLISH else HERE / "img"
P = 1000 / 60                        # pixel pitch, mm
INK, MUTED, LINE, PAPER = "#1c2126", "#5b6670", "#c9d0d6", "#ffffff"
RED, BLACK, DATA, BLUE = "#d62f2f", "#22262a", "#15803d", "#1d5fd1"
ORANGE = "#c2570c"


# ------------------------------------------------------------------ data
class Lamp:
    def __init__(self, key, ledmap, parts, colour, split_row, head_gap):
        self.key, self.colour, self.split_row = key, colour, split_row
        m = json.loads((ROOT / ledmap).read_text())
        self.w, self.h = m["width"], m["height"]
        self.gap = head_gap
        self.pos = {v: (i // self.w, i % self.w) for i, v in enumerate(m["map"]) if v >= 0}
        self.n = len(self.pos)
        self.cells = set(self.pos.values())
        self.runs = self._runs()
        s = json.loads((ROOT / parts).read_text())["slupki"]
        self.inserts = sum(s.values(), []) if isinstance(s, dict) else s

    def _runs(self):
        """Strip pieces: consecutive LEDs in one column without a jump."""
        out, cur = [], [0]
        for i in range(1, self.n):
            (r0, c0), (r1, c1) = self.pos[i - 1], self.pos[i]
            joint = self.gap and (r0 < self.split_row) != (r1 < self.split_row)
            if c0 == c1 and abs(r0 - r1) == 1 and not joint:
                cur.append(i)
            else:
                out.append(cur)
                cur = [i]
        return out + [cur]

    def xy(self, r, c):
        """Pixel centre in mm: x from the lamp axis, y down from the top pixel edge."""
        return (c + 0.5 - self.w / 2) * P, (r + 0.5) * P + (self.gap if r >= self.split_row else 0)

    def height(self):
        return self.h * P + self.gap

    def outline(self, grow=10):
        def cb(r, c):
            x, y = self.xy(r, c)
            return box(x - P / 2 - .01, y - P / 2 - .01, x + P / 2 + .01, y + P / 2 + .01)
        parts = [[rc for rc in self.cells if rc[0] < self.split_row],
                 [rc for rc in self.cells if rc[0] >= self.split_row]]
        return unary_union([unary_union([cb(*rc) for rc in p]).buffer(grow, join_style="mitre") for p in parts])


CREEPER = Lamp("creeper", "creeper/model/ledmap.json", "creeper/model/_parts.json", "#4aa53a", 8, 10)
UNICORN = Lamp("unicorn", "unicorn/model_A80/ledmap.json", "unicorn/model_A80/_parts.json", "#e79ab4", 8, 0)


# ------------------------------------------------------------------ SVG helpers
def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;")


def T(x, y, s, size=22, fill=INK, w=400, a="start", extra=""):
    return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}" font-weight="{w}" text-anchor="{a}" {extra}>{esc(translate(str(s)) if ENGLISH else s)}</text>'


def TL(x, y, lines, size=22, lh=1.35, **k):
    return "".join(T(x, y + i * size * lh, s, size, **k) for i, s in enumerate(lines))


def R(x, y, w, h, fill="none", stroke="none", sw=0, rx=0, extra=""):
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" rx="{rx}" {extra}/>'


def L(pts, stroke=INK, sw=3, extra=""):
    return f'<polyline points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in pts)}" fill="none" stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round" stroke-linecap="round" {extra}/>'


def path(d, stroke=INK, sw=3, extra=""):
    return f'<path d="{d}" fill="none" stroke="{stroke}" stroke-width="{sw}" stroke-linecap="round" {extra}/>'


def C(x, y, r, fill=INK, stroke="none", sw=0):
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'


def badge(x, y, s, r=17, fill=INK, size=19):
    return C(x, y, r, fill) + T(x, y + size * .36, s, size, "#fff", 700, "middle")


def poly(geom, f, fill, stroke, sw):
    d = ""
    for g in getattr(geom, "geoms", [geom]):
        for ring in [g.exterior, *g.interiors]:
            d += "M" + "L".join(f"{f(x, y)[0]:.1f},{f(x, y)[1]:.1f}" for x, y in ring.coords) + "Z"
    return f'<path d="{d}" fill="{fill}" fill-rule="evenodd" stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round"/>'


ARROWS = "".join(f'<marker id="a{n}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="{c}"/></marker>'
                 for n, c in (("ink", INK), ("data", DATA), ("blue", BLUE), ("red", RED), ("org", ORANGE)))


def save(name, w, h, body, bg=PAPER):
    photo = name == "01_lampki.png"
    name = FILES[name] if ENGLISH else name
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
           f'font-family="Inter, DejaVu Sans, Arial, sans-serif"><defs>{ARROWS}'
           f'<filter id="glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="16"/></filter>'
           f'</defs>{R(0, 0, w, h, bg)}{body}</svg>')
    chrome = os.environ.get("CHROME") or next(
        (c for c in map(shutil.which, ("chromium", "google-chrome", "chrome", "chromium-browser")) if c), None)
    if not chrome:
        sys.exit("Chrome/Chromium not found, set CHROME=/path/to/chrome")
    with tempfile.TemporaryDirectory() as tmp:
        page = Path(tmp) / "f.html"
        page.write_text(f'<!doctype html><meta charset="utf-8"><style>body{{margin:0}}svg{{display:block}}</style>{svg}', "utf-8")
        subprocess.run([chrome, "--headless", "--no-sandbox", "--disable-gpu", "--hide-scrollbars",
                        f"--user-data-dir={tmp}/p", f"--screenshot={IMG / name}", f"--window-size={w},{h}",
                        "--force-device-scale-factor=1.5", page.as_uri()], check=True, capture_output=True)
    from PIL import Image
    Image.open(IMG / name).convert("RGB").quantize(256, dither=Image.Dither.NONE).save(IMG / name, optimize=True) \
        if not photo else Image.open(IMG / name).convert("RGB").save(IMG / name, optimize=True)
    print(name)


# ------------------------------------------------------------------ 1. both lamps, three animation frames
def hero():
    argv, sys.argv = sys.argv, ["x", "--bez-gif"]
    sys.path[:0] = [str(ROOT / "creeper/animations"), str(ROOT / "unicorn/animations_A80")]
    import creeper_animations as CA
    import wled_animations_A80 as UA
    sys.argv = argv
    moments = [(0.6, 300, "1"), (4.35, 1500, "2"), (8.15, 2700, "3")]
    W, H, pw = 1860, 700, 606
    s = 1.1                                    # both lamps in the same scale
    b = T(W / 2, 62, "Cripolampa: creeper i jednorożec A80", 38, "#f4f6f8", 700, "middle")
    b += T(W / 2, 98, "Trzy klatki animacji: „Wybuch” (creeper) i „Płynąca tęcza” (jednorożec)", 22, "#a9b4be", 400, "middle")
    for k, (tc, tu, n) in enumerate(moments):
        x0 = 21 + k * pw
        b += R(x0 + 6, 130, pw - 12, 535, "#12161c", "#262d36", 2, 18)
        b += T(x0 + 30, 172, f"Klatka {n}", 22, "#a9b4be", 600)
        base = 632
        for lamp, cx, cols in (
                (CREEPER, x0 + 130, {(y, x): CA.a_wybuch((x, y), tc) for x, y in CA.CELLS}),
                (UNICORN, x0 + 412, UA.colors_at(2, UA.p_tecza, tu))):
            sc = s
            top = base - (lamp.height() + 10) * sc
            f = lambda x, y: (cx + x * sc, top + y * sc)
            b += poly(lamp.outline(), f, "#07090c", "#2b323b", 2)
            px = ""
            for rc in lamp.cells:
                x, y = f(*lamp.xy(*rc))
                a = (P - 1.4) * sc
                c = "#%02x%02x%02x" % tuple(int(max(0, min(255, v))) for v in cols[rc])
                px += R(x - a / 2, y - a / 2, a, a, c, rx=1.5)
            b += f'<g filter="url(#glow)" opacity=".5">{px}</g>{px}'
    save("01_lampki.png", W, H, b, "#0a0d11")


# ------------------------------------------------------------------ 2. two-colour front and print orientation
def two_colour():
    W, H = 1600, 890
    b = T(40, 56, "Druk dwukolorowy frontu", 34, w=700)
    b += T(40, 90, "Dwa pliki STL wczytane razem jako jeden obiekt z dwiema częściami", 22, MUTED)
    nat, blk = "#dfe6df", "#15181b"

    def plate(x, y, a, natural=True, lines=True):
        o = R(x - 8, y - 8, a * 4 + 16, a * 4 + 16, nat if natural else "none", "#8d9a8f" if natural else LINE, 2, 3,
              "" if natural else 'stroke-dasharray="6 6"')
        if lines:
            for i in range(1, 4):
                o += L([(x + i * a, y), (x + i * a, y + 4 * a)], blk, 5) + L([(x, y + i * a), (x + 4 * a, y + i * a)], blk, 5)
        return o
    y = 150
    b += plate(60, y, 60, True, False) + plate(440, y, 60, False, True) + plate(860, y, 60)
    b += T(372, y + 135, "+", 54, MUTED, 400, "middle") + T(752, y + 135, "=", 54, MUTED, 400, "middle")
    b += TL(60, y + 290, ["…_front_PETG_natural.stl", "Filament 1: PETG naturalny"], 20, w=600)
    b += TL(440, y + 290, ["…_front_lines_PETG_….stl", "Filament 2: PETG czarny"], 20, w=600)
    b += TL(860, y + 290, ["Jeden obiekt, dwie części", "Nie rozsuwaj ich"], 20, w=600)
    b += R(1210, 142, 350, 332, "#f4f7fb", LINE, 1.5, 12)
    b += T(1232, 180, "W slicerze", 22, w=700)
    b += TL(1232, 216, ["1. Zaznacz oba pliki i dodaj razem.", "2. „Jeden obiekt z wieloma", "    częściami?” → Tak.", "3. Lista obiektów: każdej części",
                        "    przypisz jej filament.", "4. Warstwa 0,2 mm (pierwsza też),", "    wypełnienie 100%.", "5. Lico na stole, bez podpór."], 18, 1.6)
    # section
    y0 = 545
    b += T(40, y0, "Przekrój: kolor zmienia się tylko na 2 pierwszych warstwach", 26, w=700)
    X, WD, lh = 60, 640, 22
    top = y0 + 40
    for i in range(8):
        yy = top + (7 - i) * lh
        b += R(X, yy, WD, lh, nat, "#b9c4bb", 1)
        if i < 2:
            for lx in (100, 300, 500):
                b += R(X + lx, yy, 44, lh, blk, "#4a4f54", 1)
    bed = top + 8 * lh
    b += R(X - 20, bed, WD + 40, 16, "#7d8790", rx=3)
    b += T(X + WD / 2, bed + 44, "stół drukarki (tu powstaje lico lampy)", 20, MUTED, a="middle")
    b += L([(X + WD + 16, bed - 2), (X + WD + 16, bed - 2 * lh)], ORANGE, 4) + T(X + WD + 30, bed - 14, "2 warstwy = 0,4 mm", 20, ORANGE, 600)
    b += L([(X + WD + 16, bed - 2 * lh - 6), (X + WD + 16, top)], MUTED, 4) + TL(X + WD + 30, top + 50, ["tylko naturalny,", "razem 1,6 mm"], 20, fill=MUTED, w=600)
    # LED plate flip
    x1 = 1010
    b += T(x1, y0, "Uwaga: płytę LED odwróć o 180°", 26, w=700)
    g = "#e9ebed"

    def led(x, y, up):
        o = R(x, y, 200, 44, g, "#8b949b", 2)
        for i in range(4):
            o += R(x + 14 + i * 47, y - 1 if up else y + 31, 30, 14, "#fff", "#8b949b", 2)
            o += R(x + 13 + i * 47, y - 4 if up else y + 34, 32, 6 if up else 12, PAPER)
        return o + R(x - 12, y + 46, 224, 12, "#7d8790", rx=3)
    b += led(x1 + 10, top + 50, False) + led(x1 + 330, top + 50, True)
    b += T(x1 + 270, top + 84, "→", 44, INK, 400, "middle")
    b += T(x1 + 110, top + 142, "tak leży plik STL", 20, RED, 600, "middle") + T(x1 + 430, top + 142, "tak drukuj", 20, DATA, 600, "middle")
    b += TL(x1, top + 188, ["Pliki *_LED_plate_* mają kanały na taśmę od spodu.", "Obróć je w slicerze, żeby kanały były u góry.", "Pozostałe pliki leżą już prawidłowo."], 20, fill=MUTED)
    b += T(X, bed + 74, "Rysunek nie jest w skali.", 18, MUTED)
    save("02_druk_dwukolorowy.png", W, H, b)


# ------------------------------------------------------------------ 3. heat-set inserts
def inserts():
    W, H = 1600, 1040
    b = T(40, 56, "Wtapianie insertów M3", 34, w=700)
    b += T(40, 90, "Inserty wchodzą w ramę od tyłu, przed włożeniem frontu i pozostałych części", 22, MUTED)
    brass, fr = "#d3a23a", "#9aa3aa"
    for k, title in enumerate(("1. Ustaw", "2. Wtop", "3. Wyrównaj")):
        x, y = 40, 130 + k * 300
        b += R(x, y, 520, 276, "#f7f9fa", LINE, 1.5, 12) + T(x + 22, y + 38, title, 24, w=700)
        cx, ty = x + 140, y + 158
        b += R(cx - 90, ty, 180, 100, fr) + R(cx - 25, ty, 50, 72, "#f7f9fa")
        dy = (-24, 16, 2)[k]
        b += R(cx - 28, ty + dy, 56, 54, brass, "#8a6717", 2, 3)
        for i in range(1, 5):
            b += L([(cx - 28, ty + dy + i * 11), (cx + 28, ty + dy + i * 11)], "#8a6717", 1.5)
        b += R(cx - 8, ty + dy, 16, 54, "#f3dfae")
        if k < 2:
            tip = ty + dy
            b += f'<path d="M{cx-7} {tip+26}V{tip}H{cx-20}V{tip-50}H{cx+20}V{tip}H{cx+7}V{tip+26}z" fill="#59636c"/>'
            b += L([(cx + 48, tip - 48), (cx + 48, tip - 6)], RED, 4, 'marker-end="url(#ared)"')
        else:
            b += R(cx - 70, ty - 16, 140, 16, "#59636c", rx=2)
        t = (["Insert cieńszym końcem", "w otworze ⌀4,2 × 6 mm.", "Grot prosto, bez docisku."],
             ["Lutownica ok. 245 °C.", "Sam ciężar grotu i lekki", "docisk, ok. 90% głębokości."],
             ["Dociśnij płaskim metalem", "do równa ze słupkiem.", "Trzymaj kilka sekund."])[k]
        b += TL(x + 258, y + 100, t, 18.5, 1.5)
    # location maps, from the back
    for lamp, x0, sc, title in ((CREEPER, 782, 2.0, "Creeper: 10 szt. (4 głowa + 6 tułów)"), (UNICORN, 1290, 1.9, "Jednorożec: 12 szt. (5 góra + 7 dół)")):
        b += T(x0, 150, title, 23, w=700, a="middle")
        top = 210
        f = lambda x, y: (x0 - x * sc, top + y * sc)          # mirrored: seen from the back
        out, inn = lamp.outline(), lamp.outline(5)
        b += poly(out.difference(unary_union([lamp.outline(0)])), f, lamp.colour + "66", "none", 0)
        b += poly(out, f, "none", INK, 2.5) + poly(inn, f, "none", MUTED, 1.2)
        H0 = lamp.height()
        for i, (x, y) in enumerate(sorted(lamp.inserts, key=lambda p: (-round(p[1]), -p[0])), 1):
            px, py = f(x, H0 - y)
            b += badge(px, py, i, 15, ORANGE, 17)
        sy = lamp.split_row * P + lamp.gap / 2
        b += L([f(-150 if lamp is UNICORN else -90, sy), f(150 if lamp is UNICORN else 90, sy)], BLUE, 2, 'stroke-dasharray="8 7"')
        b += T(x0, top + (H0 + 10) * sc + 38, "widok od tyłu, niebieska linia = podział", 18, MUTED, a="middle")
    b += TL(1040, 850, ["Insert: M3, ⌀ zewn. ok. 4,6 mm, długość 4–5,7 mm.", "Śruba: M3 × 8, łeb stożkowy (DIN 7991).",
                       "Sprawdź pierwszy insert śrubą, zanim wtopisz resztę."], 21, 1.55)
    save("03_inserty.png", W, H, b)


# ------------------------------------------------------------------ 4/5. LED strip layout
def led_layout(lamp, name, title, sub, sc, W, H, x0, top, notes, note_x, special):
    f = lambda x, y: (x0 + x * sc, top + y * sc)
    b = T(40, 56, title, 34, w=700) + T(40, 90, sub, 22, MUTED)
    b += poly(lamp.outline(), f, "#eef1f3", "#aab3ba", 2)
    for rc in lamp.cells:
        x, y = f(*lamp.xy(*rc))
        a = P * sc
        b += R(x - a / 2, y - a / 2, a, a, "#fff", "#dfe4e8", 1)
    ends = []
    for run in lamp.runs:
        p0, p1 = lamp.xy(*lamp.pos[run[0]]), lamp.xy(*lamp.pos[run[-1]])
        if len(run) > 1:
            d = 1 if p1[1] > p0[1] else -1
        else:                                  # single LED: keep the serpentine direction
            d = -1 if ends and ends[-1][2] > 0 else 1
        ends.append((p0, p1, d))
    half = P * sc * .46
    for run, (p0, p1, d) in zip(lamp.runs, ends):
        (xa, ya), (xb, yb) = f(*p0), f(*p1)
        lo, hi = min(ya, yb) - half, max(ya, yb) + half
        b += R(xa - 5.3 * sc, lo, 10.6 * sc, hi - lo, "#f9efcf", "#b99a3d", 1.5, 3)
        for i in run:
            x, y = f(*lamp.xy(*lamp.pos[i]))
            b += T(x, y + 6, i, 15, INK, 600, "middle")
        if len(run) > 1:
            for i in run[:-1:2]:
                x, y = f(*lamp.xy(*lamp.pos[i]))
                m = y + d * P * sc / 2
                b += f'<path d="M{x-6} {m-d*4}L{x} {m+d*5}L{x+6} {m-d*4}" fill="none" stroke="{DATA}" stroke-width="3"/>'
    for k in range(len(lamp.runs) - 1):
        (_, p1, d1), (q0, _, d2) = ends[k], ends[k + 1]
        (x1, y1), (x2, y2) = f(*p1), f(*q0)
        y1, y2 = y1 + d1 * half, y2 - d2 * half
        if k in special:
            b += special[k](x1, y1, x2, y2, f)
            continue
        if abs(y1 - y2) > 4:                   # different heights: run in the gap between the strips
            ya, yb, mid = y1 + d1 * 13, y2 - d2 * 13, (x1 + x2) / 2
            b += L([(x1, y1), (x1, ya), (mid, ya), (mid, yb), (x2, yb), (x2, y2)], DATA, 5)
            continue
        bulge = 17
        b += path(f"M{x1:.1f} {y1:.1f}C{x1:.1f} {y1+d1*bulge:.1f} {x2:.1f} {y2-d2*bulge:.1f} {x2:.1f} {y2:.1f}", DATA, 5)
    for i, lab, dx, dy, a in notes["power"]:
        x, y = f(*lamp.xy(*lamp.pos[i]))
        b += C(x, y, P * sc * .43, "none", RED, 5)
        b += L([(x + dx, y + dy), (x + (P * sc * .45 if dx > 0 else -P * sc * .45 if dx < 0 else 0), y + (0 if dx else P * sc * .45 * (1 if dy > 0 else -1)))], RED, 3)
        for j, s in enumerate(lab):
            b += T(x + dx + (8 if dx else 0), y + dy + (7 if dx else -34) + j * 24, s, 19, RED, 700, a)
    for num, (run, (p0, p1, d)) in enumerate(zip(lamp.runs, ends), 1):   # piece number at its input end
        x, y = f(*p0)
        b += badge(x + P * sc * .36, y - d * P * sc * .3, num, 11, BLUE, 13)
    y = 170
    lx = note_x
    b += T(lx, y, "Legenda", 24, w=700)
    b += R(lx, y + 24, 20, 44, "#f9efcf", "#b99a3d", 1.5, 3) + T(lx + 44, y + 52, "odcinek taśmy, liczby = numery diod", 19)
    b += f'<path d="M{lx+4} {y+92}L{lx+10} {y+101}L{lx+16} {y+92}" fill="none" stroke="{DATA}" stroke-width="3"/>' + T(lx + 44, y + 103, "kierunek strzałek na taśmie (DIN → DOUT)", 19)
    b += path(f"M{lx-2} {y+128}C{lx+2} {y+150} {lx+20} {y+150} {lx+24} {y+128}", DATA, 5) + T(lx + 44, y + 145, "mostek: 3 przewody (5 V, dane, GND)", 19)
    b += badge(lx + 11, y + 180, 1, 11, BLUE, 13) + T(lx + 44, y + 187, "kolejność lutowania odcinków", 19)
    b += C(lx + 11, y + 222, 12, "none", RED, 4) + T(lx + 44, y + 229, "tu doprowadź zasilanie 5 V i GND", 19)
    y += 300
    b += T(lx, y, "Odcinki do pocięcia", 24, w=700)
    cnt = {}
    for r in lamp.runs:
        cnt[len(r)] = cnt.get(len(r), 0) + 1
    for i, (n, c) in enumerate(sorted(cnt.items(), reverse=True)):
        b += T(lx + (i // 6) * 270, y + 36 + (i % 6) * 30, f"{c} × {n} " + ("dioda" if n == 1 else "diody" if n % 10 in (2, 3, 4) and n not in (12, 13) else "diod") + f"  ({n * P / 10:.1f} cm)".replace(".", ","), 19)
    y += 36 + min(6, len(cnt)) * 30 + 24
    b += T(lx, y, f"Razem: {len(lamp.runs)} odcinków, {lamp.n} diod", 20, w=700)
    b += TL(lx, y + 60, notes["text"], 19, 1.55)
    save(name, W, H, b)


def led_creeper():
    def to_head(x1, y1, x2, y2, f):
        px, py = f(0, 8 * P + 5)
        yb, gx = y1 + 34, f(-P, 0)[0]
        d = f"M{x1:.0f} {y1:.0f}V{yb:.0f}H{gx:.0f}" + f"M{gx:.0f} {yb:.0f}V{py+30:.0f}L{px:.0f} {py:.0f}L{px+34:.0f} {py-10:.0f}H{x2:.0f}V{y2:.0f}"
        return path(d, ORANGE, 5, 'stroke-dasharray="12 9"') + C(px, py, 9, ORANGE)
    led_layout(CREEPER, "04_led_creeper.png", "Creeper: układ i kolejność taśmy LED",
               "Widok od strony diod. Tak samo leży płyta na stole i tak samo wygląda gotowa lampa od frontu.",
               3.1, 1600, 1300, 420, 160,
               {"power": [(0, ["START: dane", "+ 5 V i GND"], 62, 0, "start"), (84, ["zasilanie głowy", "5 V i GND"], 76, 0, "start")],
                "text": ["Start: dioda 0, prawa stopa na dole.", "Najpierw stopy i tułów (0–83), potem głowa (84–147).", "",
                         "Pomarańczowa linia przerywana: przewód", "z diody 83 do 84. Biegnie za płytą LED i przechodzi",
                         "przez przepust 12 × 6 mm w spodzie głowy.", "",
                         "Dioda 0 jest po prawej tylko od strony diod.", "Od tyłu lampy strony są zamienione."]},
               980, {9: to_head})


def led_unicorn():
    def skip(x1, y1, x2, y2, f):
        return path(f"M{x1:.0f} {y1:.0f}V{y2:.0f}", DATA, 5)

    def leg_to_head(x1, y1, x2, y2, f):
        xx = f(4 * P, 0)[0]
        return path(f"M{x1:.0f} {y1:.0f}V{y1+12:.0f}H{xx:.0f}V{y2+18:.0f}H{x2:.0f}V{y2:.0f}", ORANGE, 5, 'stroke-dasharray="12 9"')
    k = [r[-1] for r in UNICORN.runs]
    led_layout(UNICORN, "05_led_jednorozec.png", "Jednorożec A80: układ i kolejność taśmy LED",
               "Widok od strony diod. Tak samo leżą płyty na stole i tak samo wygląda gotowa lampa od frontu.",
               3.55, 1800, 1150, 540, 170,
               {"power": [(0, ["START: dane", "+ 5 V i GND"], 0, -118, "middle"), (125, ["KONIEC:", "5 V i GND"], 78, 0, "start")],
                "text": ["Start: dioda 0, ogon u góry po lewej.", "Koniec: dioda 125, pysk.", "",
                         "Obie połówki płyty połóż obok siebie. Odcinki", "przechodzą przez podział bez cięcia.", "",
                         "Pomarańczowa linia przerywana: przewód", "z nogi (dioda 112) do głowy (dioda 113),", "poprowadzony za płytą LED.", "",
                         "Kolejność według zmontowanej lampy", "(unicorn/model_A80/ledmap.json)."]},
               1210, {k.index(112): leg_to_head, k.index(107): skip, k.index(117): skip, k.index(18): skip})


# ------------------------------------------------------------------ 6. soldering detail
def solder():
    W, H = 1600, 960
    b = T(40, 56, "Mostek między dwiema kolumnami", 34, w=700)
    b += T(40, 90, "Widok od strony diod, dolny koniec dwóch sąsiednich odcinków", 22, MUTED)
    b += R(40, 130, 860, 730, "#e9ecee", "#aab3ba", 2, 6)
    pads_y = 520
    cols = ((250, 1, ("GND", "DOUT", "5V")), (690, -1, ("5V", "DIN", "GND")))
    for cx, d, labs in cols:
        b += R(cx - 105, pads_y + 34, 210, 310, PAPER, "#aab3ba", 2)                # notch
        b += R(cx - 145, 130, 290, pads_y - 130 + 64, "#fbf4dc", "#b99a3d", 2)
        for yy in (230, 400):
            b += R(cx - 42, yy - 42, 84, 84, "#fff", "#8b949b", 2, 6) + C(cx, yy, 28, "#fdf0b0", "#d9c56a", 2)
        a, z = (290, 338) if d > 0 else (338, 290)
        b += L([(cx + 100, a), (cx + 100, z)], DATA, 6, 'marker-end="url(#adata)"')
        for i, s in enumerate(labs):
            x = cx - 88 + i * 88
            b += R(x - 27, pads_y - 6, 54, 62, "#d8a657", "#8a6717", 2, 8)
            b += T(x, pads_y - 20, s, 21, {"5V": RED, "GND": BLACK}.get(s, DATA), 700, "middle")
    b += T(250, 164, "odcinek n (koniec)", 21, w=700, a="middle") + T(690, 164, "odcinek n + 1 (początek)", 21, w=700, a="middle")
    for x1, x2, dep, c in ((338, 602, 90, RED), (250, 690, 165, DATA), (162, 778, 240, BLACK)):
        y = pads_y + 32
        b += path(f"M{x1} {y}V{y+dep-26}Q{x1} {y+dep} {x1+26} {y+dep}H{x2-26}Q{x2} {y+dep} {x2} {y+dep-26}V{y}", c, 11)
        b += C(x1, y - 6, 15, "#c9ced2", "#7d868d", 2) + C(x2, y - 6, 15, "#c9ced2", "#7d868d", 2)
    b += T(470, 838, "nacięcia 7 mm w płycie: przewody schodzą nimi na tył", 19, MUTED, a="middle")
    x = 950
    b += T(x, 160, "Jak lutować", 26, w=700)
    steps = [["Potnij taśmę na linii cięcia, przez środek padów."],
             ["Pocynuj pady i końce przewodów. Potem tylko", "je złącz, po 1–2 sekundy na pad."],
             ["Łącz 5V z 5V, GND z GND, a DOUT z DIN", "następnego odcinka."],
             ["Czytaj opisy na taśmie. Kolejność padów", "zależy od producenta taśmy."],
             ["Przewody 22 AWG, ok. 3–4 cm. Przełóż je przez", "nacięcia, żeby leżały płasko za płytą."],
             ["Sprawdź miernikiem, czy 5V i GND nie są zwarte.", "Rób to po każdych kilku mostkach."]]
    y = 208
    for i, s in enumerate(steps, 1):
        b += badge(x + 17, y, i, 17, BLUE, 18) + TL(x + 50, y + 7, s, 21, 1.4)
        y += 42 + 30 * len(s)
    b += R(x, y + 14, 610, 128, "#fdf1ef", RED, 2, 10)
    b += T(x + 22, y + 50, "Najczęstszy błąd", 21, RED, 700)
    b += TL(x + 22, y + 82, ["Dwa odcinki ułożone w tę samą stronę. Strzałki w sąsiednich", "kolumnach mają iść na przemian: w dół, w górę."], 19, 1.5)
    save("06_lutowanie_mostka.png", W, H, b)


# ------------------------------------------------------------------ 7. wiring
def wiring():
    W, H = 1700, 1130
    b = T(40, 56, "Schemat połączeń (taki sam w obu lampach)", 34, w=700)
    b += T(40, 90, "Najpierw wgraj WLED przez USB. Nie podłączaj USB i zasilacza 5 V jednocześnie.", 22, RED, 600)
    y5, yg = 170, 1040

    def blk(x, y, w, h, t, sub="", fill="#f4f7fb", col=INK):
        return R(x, y, w, h, fill, col, 2.5, 10) + T(x + w / 2, y + 34, t, 22, w=700, a="middle") + (T(x + w / 2, y + 60, sub, 17, MUTED, a="middle") if sub else "")

    def pin(x, y, s, side, col=INK):
        return C(x, y, 6, col) + T(x + (12 if side == "l" else -12), y + 6, s, 17, w=600, a="start" if side == "l" else "end")

    def dot(x, y, c):
        return C(x, y, 7, c)
    # rails
    b += L([(250, y5), (1600, y5)], RED, 6) + L([(250, yg), (1600, yg)], BLACK, 6)
    b += T(1604, y5 - 16, "+5 V", 22, RED, 700, "end") + T(1604, yg + 34, "GND (wspólna masa)", 22, BLACK, 700, "end")
    # PSU
    b += blk(40, 520, 170, 150, "Zasilacz", "5 V, 6 A")
    b += L([(125, 520), (125, y5), (250, y5)], RED, 6) + L([(125, 670), (125, yg), (250, yg)], BLACK, 6)
    # ESP
    ex, ey, ew, eh = 560, 330, 250, 520
    b += blk(ex, ey, ew, eh, "ESP32-S3", "SuperMini")
    b += L([(ex + 125, ey), (ex + 125, y5)], RED, 4) + dot(ex + 125, y5, RED) + T(ex + 137, ey - 12, "5V", 17, RED, 700)
    b += L([(ex + 125, ey + eh), (ex + 125, yg)], BLACK, 4) + dot(ex + 125, yg, BLACK) + T(ex + 137, ey + eh + 26, "GND", 17, BLACK, 700)
    # shifter
    sx, sy, sw, sh = 980, 330, 230, 200
    b += blk(sx, sy, sw, sh, "74AHCT125N", "3,3 V → 5 V")
    b += L([(sx + 115, sy), (sx + 115, y5)], RED, 4) + dot(sx + 115, y5, RED) + T(sx + 127, sy - 12, "nóżka 14", 17, RED, 700)
    b += L([(sx + 115, sy + sh), (sx + 115, yg)], BLACK, 4) + dot(sx + 115, yg, BLACK)
    b += TL(sx + 127, sy + sh + 28, ["nóżki 7 i 1", "oraz wolne wejścia", "4, 5, 9, 10, 12, 13"], 17, fill=BLACK, w=600)
    yd = sy + 120
    b += L([(ex + ew, yd), (sx, yd)], DATA, 5) + pin(ex + ew, yd, "GPIO4", "r", DATA) + pin(sx, yd, "2", "l", DATA)
    b += pin(sx + sw, yd, "3", "r", DATA) + L([(sx + sw, yd), (1290, yd)], DATA, 5)
    b += R(1290, yd - 14, 80, 28, "#fff", DATA, 3, 4) + T(1330, yd - 26, "330 Ω", 18, DATA, 700, "middle")
    # strip
    tx = 1440
    b += blk(tx, 330, 220, 330, "Taśma LED", "dioda 0", "#fbf4dc", "#b99a3d")
    b += L([(1370, yd), (tx, yd)], DATA, 5) + pin(tx, yd, "DIN", "l", DATA)
    b += L([(tx + 110, 330), (tx + 110, y5)], RED, 4) + dot(tx + 110, y5, RED) + T(tx + 122, 318, "5V", 17, RED, 700)
    b += L([(tx + 110, 660), (tx + 110, yg)], BLACK, 4) + dot(tx + 110, yg, BLACK) + T(tx + 122, 686, "GND", 17, BLACK, 700)
    b += TL(tx + 14, 520, ["Drugie zasilanie", "5 V i GND: patrz", "czerwone kółka", "na układzie taśmy."], 17, fill=MUTED)
    # capacitor
    kx = 1392
    b += L([(kx, y5), (kx, 760)], RED, 4) + L([(kx, 778), (kx, yg)], BLACK, 4) + dot(kx, y5, RED) + dot(kx, yg, BLACK)
    b = b.replace(f'<polyline points="1370.0,{yd:.1f} {tx:.1f},{yd:.1f}"', f'<circle cx="{kx}" cy="{yd}" r="12" fill="#fff"/><polyline points="1370.0,{yd:.1f} {tx:.1f},{yd:.1f}"', 1)
    b += R(kx - 28, 758, 56, 6, RED) + R(kx - 28, 774, 56, 6, BLACK)
    b += TL(kx - 40, 766, ["1000 µF / 10 V", "pasek (–) do GND"], 17, w=600, a="end")
    # sensors on the left
    b += blk(280, 330, 170, 130, "TTP223", "dotyk (opcja)")
    b += blk(280, 500, 170, 200, "INMP441", "mikrofon (opcja)")
    b += blk(280, 730, 170, 115, "Buzzer", "pasywny (opcja)")
    b += L([(450, 430), (ex, 430)], ORANGE, 4) + pin(450, 430, "I/O", "r", ORANGE) + pin(ex, 430, "GPIO12", "l", ORANGE)
    for i, (s, g) in enumerate((("SD", "GPIO8"), ("WS", "GPIO9"), ("SCK", "GPIO10"))):
        yy = 600 + i * 38
        b += L([(450, yy), (ex, yy)], BLUE, 4) + pin(450, yy, s, "r", BLUE) + pin(ex, yy, g, "l", BLUE)
    b += L([(450, 822), (ex, 822)], "#7c3aed", 4) + pin(450, 822, "+", "r", "#7c3aed") + pin(ex, 822, "GPIO13", "l", "#7c3aed")
    b += TL(280, 890, ["TTP223: VCC → 3V3, GND → GND", "INMP441: VDD → 3V3, GND i L/R → GND", "Buzzer: – → GND"], 17, 1.5, w=600)
    b += T(280, 984, "Czujniki zasilaj z 3V3, nie z 5 V.", 17, RED, 700)
    b += TL(ex + ew + 26, 860, ["100 nF między", "nóżki 14 i 7", "(jeśli masz)"], 17, fill=MUTED)
    save("07_schemat.png", W, H, b)


if __name__ == "__main__":
    IMG.mkdir(parents=True, exist_ok=True)
    todo = [a for a in sys.argv[1:] if a != "--en"]
    for fn in (hero, two_colour, inserts, led_creeper, led_unicorn, solder, wiring):
        if not todo or fn.__name__ in todo:
            fn()
