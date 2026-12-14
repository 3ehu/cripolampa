"""Cripolampa - unicorn, version A80 (16 x 15 grid, 126 WS2812B LEDs).
WLED animations: LED map (ledmap.json), segments, presets.json and GIF previews.

The previews are NOT "pretty" hand-drawn effects: every frame is computed with the formulas
of the WLED effects (Solid, Blink, Breathe, Rainbow, Running) on the logical LED order from ledmap.json,
so this is how it should look on the lamp after uploading the files.

Run (in this folder):  python3 wled_animations_A80.py   (Pillow + shapely)
"""
import os, sys, json, math, colorsys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import animations as AN           # frame renderer (sets J.S = 1.6)
import unicorn as J
from PIL import Image, ImageDraw

SEG = J.version_A80()[0]
N = len(SEG.pix)
FT = 1000 // 42                 # WLED FRAMETIME (42 fps)

# ------------------------------------------------------------------ physical order
# Actual strip path in the assembled lamp (test photos 2026-12-10):
# (column, start_row, end_row) in strip order; rows without a pixel are skipped.
RUNS = [(0, 9, 14), (1, 13, 8), (2, 8, 12), (3, 11, 11), (4, 8, 8), (4, 10, 14), (5, 14, 6),
        (6, 4, 12), (7, 14, 3), (8, 2, 12), (9, 14, 2), (10, 3, 14), (11, 12, 2),
        (12, 1, 7), (12, 10, 14), (13, 7, 0), (14, 4, 7), (15, 6, 5)]

def physical_order():
    """LED order on the strip: start at the top-left of the tail, column by column towards the head."""
    seq = []
    for c, a, b in RUNS:
        step = 1 if b >= a else -1
        seq += [(r, c) for r in range(a, b + step, step) if (r, c) in SEG.pix]
    return seq                     # list of (r, c), index = LED number on the strip

PHYS = physical_order()
assert len(PHYS) == N == 126 and len(set(PHYS)) == N
PIDX = {rc: i for i, rc in enumerate(PHYS)}

# ------------------------------------------------------------------ logical segments
HORN_RC = (0, 13)
def dist_horn(rc): return math.hypot(rc[0] - HORN_RC[0], rc[1] - HORN_RC[1])
LEGS = {'Noga tylna': (4, 5), 'Noga przednia dalsza': (12,),
        'Noga tylna dalsza': (7,), 'Noga przednia': (9, 10)}

def build_segments():
    pix = SEG.pix
    used = set()
    def take(name, pred, key):
        cells = sorted([rc for rc, ch in pix.items() if rc not in used and pred(rc, ch)], key=key)
        used.update(cells); return (name, cells)
    segs = [
        # the rainbow flows from the forelock to the tail tip; index 0 = tail tip
        take("Grzywa i ogon", lambda rc, ch: ch in "ROYGBV", lambda rc: (rc[1] - rc[0], rc[0])),
        take("Rog", lambda rc, ch: ch in "hH", lambda rc: -rc[0]),            # from base to tip
        take("Oko", lambda rc, ch: ch == 'E', lambda rc: rc),
        take("Chrapy", lambda rc, ch: ch == 'N', lambda rc: rc),
        take("Kopyta", lambda rc, ch: ch in "Ff", lambda rc: rc[1]),
    ]
    for name, cols in LEGS.items():
        segs.append(take(name, lambda rc, ch, cols=cols: rc[0] >= 13 and rc[1] in cols, lambda rc: rc))
    segs.append(take("Cialo", lambda rc, ch: ch == 'W', dist_horn))          # outward from the horn
    segs.append(take("Cien", lambda rc, ch: ch in "Ss", dist_horn))
    assert len(used) == N, len(used)
    # segment order on the map (diagonal leg pairs next to each other)
    want = ["Grzywa i ogon", "Rog", "Oko", "Chrapy", "Cialo", "Cien",
            "Noga tylna", "Noga przednia dalsza", "Noga tylna dalsza", "Noga przednia", "Kopyta"]
    by = dict(segs)
    out, start = [], 0
    for n in want:
        out.append(dict(name=n, cells=by[n], start=start, stop=start + len(by[n])))
        start += len(by[n])
    return out

SEGS = build_segments()
LOGICAL = [rc for s in SEGS for rc in s['cells']]           # logical index -> (r, c)
LEDMAP = [PIDX[rc] for rc in LOGICAL]                       # logical -> physical (WLED format)
SEGOF = {}
for k, s in enumerate(SEGS):
    for i, rc in enumerate(s['cells']):
        SEGOF[rc] = (k, i, len(s['cells']))

C = {k: list(v) for k, v in J.COL.items()}
BLACK = [0, 0, 0]

# ------------------------------------------------------------------ WLED effects (simplified formulas from FX.cpp)
def hsv(h, s=1.0, v=1.0):
    r, g, b = colorsys.hsv_to_rgb(h % 1.0, s, v); return [int(r * 255), int(g * 255), int(b * 255)]
def blend(a, b, t8):  # like color_blend(a, b, t): t=0 -> a, t=255 -> b
    t = t8 / 255; return [int(a[i] * (1 - t) + b[i] * t) for i in range(3)]
def sin8(a): return int(128 + 127.5 * math.sin(2 * math.pi * (a % 256) / 256))

def fx_solid(seg, i, n, ms): return seg['col'][0]

def fx_blink(seg, i, n, ms):
    cyc = (255 - seg['sx']) * 20
    on = FT + ((cyc * seg['ix']) >> 8)
    cyc += FT * 2
    return seg['col'][0] if ms % cyc <= on else seg['col'][1]

def fx_breathe(seg, i, n, ms):
    cnt = (ms * ((seg['sx'] >> 3) + 10)) & 0xFFFF
    cnt = (cnt >> 2) + (cnt >> 4)
    var = 0
    if cnt < 16384:
        if cnt > 8192: cnt = 8192 - (cnt - 8192)
        var = int(32767 * math.sin(math.pi / 2 * cnt / 8192)) // 103   # sin16
    lum = min(255, 30 + var)
    c1 = hsv(i / n * 0.9) if seg.get('pal') == 11 else seg['col'][0]
    return blend(seg['col'][1], c1, lum)

def fx_rainbow(seg, i, n, ms):
    cnt = (ms * ((seg['sx'] >> 2) + 2)) >> 8
    idx = (i * (16 << (seg['ix'] // 29)) // n + cnt) & 0xFF
    return hsv(idx / 256)

def fx_running(seg, i, n, ms):
    xs = seg['ix'] >> 2
    cnt = (ms * seg['sx']) >> 9
    s = sin8(i * xs - cnt)
    return blend(seg['col'][1], seg['col'][0], s)

FX = {0: ("Solid", fx_solid), 1: ("Blink", fx_blink), 2: ("Breathe", fx_breathe),
      9: ("Rainbow", fx_rainbow), 15: ("Running", fx_running)}

# ------------------------------------------------------------------ presets
def base():
    """Static image: every segment in the colour of the drawing."""
    return {
        "Grzywa i ogon": dict(fx=9, sx=0, ix=128, col=[C['R'], BLACK]),    # very slow rainbow drift
        "Rog": dict(fx=0, col=[C['h'], C['H']]),
        "Oko": dict(fx=1, sx=30, ix=12, col=[C['S'], C['E']]),             # blink about every 4.5 s
        "Chrapy": dict(fx=0, col=[C['N'], BLACK]),
        "Cialo": dict(fx=0, col=[C['W'], BLACK]),
        "Cien": dict(fx=0, col=[C['S'], BLACK]),
        "Noga tylna": dict(fx=0, col=[C['W'], BLACK]),
        "Noga przednia dalsza": dict(fx=0, col=[C['s'], BLACK]),
        "Noga tylna dalsza": dict(fx=0, col=[C['s'], BLACK]),
        "Noga przednia": dict(fx=0, col=[C['W'], BLACK]),
        "Kopyta": dict(fx=0, col=[C['F'], BLACK]),
    }

def p_spokojna():
    b = base()
    b["Rog"] = dict(fx=2, sx=40, ix=128, col=[C['h'], C['H']])
    return b

def p_tecza():
    b = base()
    b["Grzywa i ogon"] = dict(fx=9, sx=60, ix=128, col=[C['R'], BLACK])
    return b

def p_iskra():
    b = base()
    b["Grzywa i ogon"] = dict(fx=9, sx=40, ix=128, col=[C['R'], BLACK])
    b["Rog"] = dict(fx=2, sx=200, ix=128, col=[[255, 252, 225], C['H']])
    b["Cialo"] = dict(fx=15, sx=90, ix=72, col=[[255, 205, 110], C['W']])
    b["Cien"] = dict(fx=15, sx=90, ix=72, col=[[235, 185, 120], C['S']])
    return b

def p_galop():
    b = base()
    b["Grzywa i ogon"] = dict(fx=9, sx=170, ix=160, col=[C['R'], BLACK])
    dim = [45, 40, 60]
    for n, c, first in [("Noga tylna", C['W'], True), ("Noga przednia dalsza", C['s'], True),
                        ("Noga tylna dalsza", C['s'], False), ("Noga przednia", C['W'], False)]:
        b[n] = dict(fx=1, sx=232, ix=128, col=[c, dim] if first else [dim, c])
    return b

def p_sen():
    b = base()
    for n, s in b.items():
        col = J.mix(tuple(s['col'][0]), (120, 140, 255), 0.25)
        b[n] = dict(fx=2, sx=0, ix=128, col=[list(col), BLACK])
    b["Grzywa i ogon"]["pal"] = 11
    b["Oko"] = dict(fx=2, sx=0, ix=128, col=[C['S'], BLACK])                 # eye closed
    return b

def p_teczowy():
    return None   # one segment on map 1 (physical order = columns from the left)

PRESETS = [
    # id, key, name, function, brightness, description
    (1, "spokojna_lampka", "Spokojna lampka", p_spokojna, 110,
     "Kolory jak na rysunku, tecza w grzywie dryfuje bardzo wolno (pelny obrot ok. 30 s), rog lagodnie oddycha, oko mruga co ok. 4,5 s."),
    (2, "plynaca_tecza", "Plynaca tecza", p_tecza, 140,
     "Tecza plynie od grzywki na czole przez grzywe do konca ogona (ok. 4 s na pelny obrot), reszta statyczna, oko mruga."),
    (3, "magiczna_iskra", "Magiczna iskra", p_iskra, 150,
     "Rog co ok. 1,5 s rozblyska na bialo, a od rogu przez cale cialo rozchodza sie zlote fale. Grzywa powoli teczowa, oko mruga."),
    (4, "galop", "Galop", p_galop, 150,
     "Nogi zapalaja sie parami po przekatnej (tylna blizsza + przednia dalsza, potem druga para), grzywa i ogon migaja szybka tecza."),
    (5, "teczowy_jednorozec", "Teczowy jednorozec", p_teczowy, 120,
     "Imprezowo: cala sylwetka w teczy przesuwajacej sie od ogona do pyska."),
    (6, "sen", "Sen (lampka nocna)", p_sen, 50,
     "Przyciemnione, chlodniejsze kolory powoli oddychaja (ok. 6,5 s), oko zamkniete; lampka sama gasnie po 30 minutach."),
]

def seg_json(k, s, st):
    d = {"id": k, "start": s['start'], "stop": s['stop'], "n": s['name'], "on": True, "bri": 255,
         "fx": st['fx'], "sx": st.get('sx', 128), "ix": st.get('ix', 128), "pal": st.get('pal', 0),
         "col": [st['col'][0], st['col'][1], BLACK], "rev": False, "mi": False, "sel": k == 0}
    return d

# English file names for the preset keys (keys and preset names on the lamp stay unchanged)
FILE_NAME = {"spokojna_lampka": "calm_lamp", "plynaca_tecza": "flowing_rainbow", "magiczna_iskra": "magic_spark",
             "galop": "gallop", "teczowy_jednorozec": "rainbow_unicorn", "sen": "sleep"}


def preset_json(pid, key, name, fn, bri):
    st = fn()
    if st is None:   # rainbow: ledmap1 (identity), one segment
        segs = [{"id": 0, "start": 0, "stop": N, "n": "Calosc", "on": True, "bri": 255, "fx": 9,
                 "sx": 90, "ix": 128, "pal": 0, "col": [C['R'], BLACK, BLACK], "rev": True, "sel": True}]
        segs += [{"id": k, "stop": 0} for k in range(1, len(SEGS))]
        return {"n": name, "on": True, "bri": bri, "transition": 7, "ledmap": 1, "mainseg": 0, "seg": segs}
    segs = [seg_json(k, s, st[s['name']]) for k, s in enumerate(SEGS)]
    d = {"n": name, "on": True, "bri": bri, "transition": 7, "ledmap": 0, "mainseg": 0, "seg": segs}
    if key == "sen":
        d["nl"] = {"on": True, "dur": 30, "mode": 1, "tbri": 0}
    return d

# ------------------------------------------------------------------ preview
def colors_at(pid, fn, ms):
    """Colour of every cell (r, c) at time ms, computed with WLED formulas."""
    st = fn()
    out = {}
    if st is None:
        seg = dict(fx=9, sx=90, ix=128)
        for p, rc in enumerate(PHYS):
            i = N - 1 - p                        # rev: True
            out[rc] = fx_rainbow(seg, i, N, ms)
        return out
    for rc, (k, i, n) in SEGOF.items():
        s = st[SEGS[k]['name']]
        out[rc] = FX[s['fx']][1](s, i, n, ms)
    return out

def apply_bri(c, bri):  # global brightness rescaled so the preview is readable
    k = 0.45 + 0.55 * bri / 150
    return tuple(max(0, min(255, int(v * k))) for v in c)

FRAMES, MS = 90, 70            # 6.3 s
def render_all():
    R = AN.Renderer([SEG])
    order = [rc for (rc, ch) in SEG.pix.items()]   # cell order in the renderer
    allf = {}
    for pid, key, name, fn, bri, opis in PRESETS:
        frames = []
        for f in range(FRAMES):
            ms = 1000 + f * MS
            cols = colors_at(pid, fn, ms)
            img = R.frame([apply_bri(cols[rc], bri) for rc in order])
            frames.append(AN.label(img, f"{pid}. {name}", "preview computed with WLED effect formulas"))
        allf[key] = frames
        q = [fr.quantize(colors=128, method=Image.Quantize.MEDIANCUT) for fr in frames]
        q[0].save(os.path.join(HERE, f"{pid}_{FILE_NAME[key]}.gif"), save_all=True, append_images=q[1:],
                  duration=MS, loop=0, optimize=True)
        print("gif", key)
    w, h = allf[PRESETS[0][1]][0].size
    sc = 0.36; tw, th = int(w * sc), int(h * sc)
    grid = []
    for f in range(0, FRAMES):
        g = Image.new('RGB', (tw * 3, th * 2), AN.BG)
        for k, p in enumerate(PRESETS):
            g.paste(allf[p[1]][f].resize((tw, th), Image.LANCZOS), ((k % 3) * tw, (k // 3) * th))
        grid.append(g.quantize(colors=160, method=Image.Quantize.MEDIANCUT))
    grid[0].save(os.path.join(HERE, "0_all.gif"), save_all=True, append_images=grid[1:],
                 duration=MS, loop=0, optimize=True)
    sheet = Image.new('RGB', (tw * 3, th * 2), AN.BG)
    for k, p in enumerate(PRESETS):
        sheet.paste(allf[p[1]][FRAMES // 3].resize((tw, th), Image.LANCZOS), ((k % 3) * tw, (k // 3) * th))
    sheet.save(os.path.join(HERE, "0_frames.png"))
    segment_map(R, order)

SEGCOL = [(255, 90, 140), (255, 200, 60), (40, 40, 140), (255, 140, 180), (235, 235, 240), (170, 150, 220),
          (90, 200, 255), (60, 120, 230), (120, 230, 140), (40, 170, 90), (150, 90, 220)]
def segment_map(R, order):
    cols = [SEGCOL[SEGOF[rc][0]] for rc in order]
    img = R.frame(cols)
    d = ImageDraw.Draw(img)
    f = J.font(11, True)
    for (key, pts, inner, shifted), rc in zip(R.cells, order):
        x = sum(p[0] for p in pts[:-1]) / 4; y = sum(p[1] for p in pts[:-1]) / 4
        txt = str(LOGICAL.index(rc))
        d.text((x, y), txt, font=f, fill=(0, 0, 0), anchor="mm")
    W = img.width + 360
    out = Image.new('RGB', (W, max(img.height, 40 + 30 * len(SEGS)) + 60), AN.BG)
    out.paste(img, (0, 60))
    d = ImageDraw.Draw(out)
    d.text((24, 16), "WLED segments (numbers = logical LED number after ledmap.json)", font=J.font(20, True),
           fill=(235, 235, 240))
    y = 90
    for k, s in enumerate(SEGS):
        d.rectangle([img.width + 10, y, img.width + 30, y + 20], fill=SEGCOL[k])
        d.text((img.width + 40, y + 2), f"{k}: {s['name']}  {s['start']}-{s['stop'] - 1}  ({s['stop'] - s['start']})",
               font=J.font(15), fill=(220, 220, 225))
        y += 30
    out.save(os.path.join(HERE, "segments_map.png"))

def write_wled_files():
    with open(os.path.join(HERE, "ledmap.json"), "w") as f:
        f.write('{"n":"jednorozec A80 - grupy","map":' + json.dumps(LEDMAP, separators=(',', ':')) + '}\n')
    with open(os.path.join(HERE, "ledmap1.json"), "w") as f:
        f.write('{"n":"jednorozec A80 - kolumny","map":' + json.dumps(list(range(N)), separators=(',', ':')) + '}\n')
    pres = {"0": {}}
    for pid, key, name, fn, bri, opis in PRESETS:
        pres[str(pid)] = preset_json(pid, key, name, fn, bri)
    pres["10"] = {"n": "Pokaz (cykl)", "playlist": {"ps": [1, 2, 3, 4, 5], "dur": [600, 600, 600, 600, 600],
                                                    "transition": [20] * 5, "repeat": 0, "end": 1}, "on": True}
    with open(os.path.join(HERE, "presets.json"), "w") as f:
        json.dump(pres, f, indent=1)
    for pid, key, name, fn, bri, opis in PRESETS:
        with open(os.path.join(HERE, "presets", f"{pid}_{FILE_NAME[key]}.json"), "w") as f:
            json.dump(preset_json(pid, key, name, fn, bri), f, separators=(',', ':'))
    with open(os.path.join(HERE, "segments.json"), "w") as f:
        json.dump([{k: s[k] for k in ("name", "start", "stop")} for s in SEGS], f, indent=1)

if __name__ == '__main__':
    os.makedirs(os.path.join(HERE, "presets"), exist_ok=True)
    write_wled_files()
    for s in SEGS: print(s['name'], s['start'], s['stop'])
    if '--bez-gif' not in sys.argv:
        render_all()
