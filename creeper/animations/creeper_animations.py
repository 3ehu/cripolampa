"""Cripolampa - creeper ("whole figure" version): LED animations.

Run:  python3 creeper_animations.py
Output:
  preview/anim_*.gif   - animation preview on the lamp render (night)
  preview/anim_*.mp4   - the same as MP4 (if ffmpeg is available)
  wled_gif/*.gif       - native 10 x 20 px GIFs for the WLED "Image" effect (pixel = LED, per ledmap.json)
  preview/frames_*.png - selected frames side by side
  strip_order.png      - diagram of the LED order on the strip (per ledmap.json)

Strip order (2026-12-09, looking at the front): start at the bottom of the right foot, vertical serpentine
column by column to the left through the feet and body, from the last column of the left foot over to the right column
of the head (from the bottom) and on as a serpentine to the left through the head.
"""
import os, sys, math, random, colorsys, json, subprocess, shutil
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
CREEPER = os.path.dirname(HERE)
RENDER_DAY = os.path.join(CREEPER, "render_creeper.png")
RENDER_NIGHT = os.path.join(CREEPER, "render_creeper_night.png")
LEDMAP = os.path.join(CREEPER, "model", "ledmap.json")
OUT_PV = os.path.join(HERE, "preview")
OUT_W = os.path.join(HERE, "wled_gif")

W, H = 10, 20                     # WLED matrix
FPS = 20
MS = 1000 // FPS
OFF = np.array([26, 28, 30], float)      # LED that is off behind a transparent front (night)
WHITE = np.array([255, 255, 255], float)

lm = json.load(open(LEDMAP))
CELLS = [(x, y) for y in range(H) for x in range(W) if lm["map"][y * W + x] >= 0]
assert len(CELLS) == 148
PHYS = sorted(CELLS, key=lambda c: lm["map"][c[1] * W + c[0]])   # index = LED number on the strip
PIDX = {c: i for i, c in enumerate(PHYS)}
N_LOW = sum(1 for c in CELLS if c[1] >= 8)                          # feet and body LEDs (84)

# --- face and claws (matrix coordinates x=column, y=row) ---
EYES = {(2, 2), (3, 2), (2, 3), (3, 3), (6, 2), (7, 2), (6, 3), (7, 3)}
MOUTH = {(4, 4), (5, 4), (3, 5), (4, 5), (5, 5), (6, 5), (3, 6), (4, 6), (5, 6), (6, 6), (3, 7), (6, 7)}
FACE = EYES | MOUTH
CLAWS = {(0, 19), (1, 19), (2, 19), (7, 19), (8, 19), (9, 19)}


# ---------------- render geometry: homographies grid -> image ----------------
def homography(src, dst):
    A = []
    for (x, y), (u, v) in zip(src, dst):
        A.append([-x, -y, -1, 0, 0, 0, u * x, u * y, u])
        A.append([0, 0, 0, -x, -y, -1, v * x, v * y, v])
    _, _, vt = np.linalg.svd(np.array(A, float))
    return vt[-1].reshape(3, 3) / vt[-1][-1]

def apply(Hm, x, y):
    p = Hm @ np.array([x, y, 1.0])
    return p[0] / p[2], p[1] / p[2]

# corners of the LED field read from render_creeper.png (coordinates in cell units)
H_HEAD = homography([(1, 0), (9, 0), (9, 8), (1, 8)],
                    [(432, 263), (813, 262), (809, 685), (437, 712)])
H_LOW = homography([(2, 8), (8, 8), (0, 17), (10, 17), (0, 20), (10, 20)],
                   [(487, 743), (763, 720), (393, 1234), (844, 1158), (395, 1385), (842, 1298)])

def cell_quad(x, y, inset=0.07):
    Hm = H_HEAD if y < 8 else H_LOW
    return [apply(Hm, x + dx, y + dy) for dx, dy in
            [(inset, inset), (1 - inset, inset), (1 - inset, 1 - inset), (inset, 1 - inset)]]

def cell_center(x, y):
    return apply(H_HEAD if y < 8 else H_LOW, x + 0.5, y + 0.5)

CROP = (285, 200, 925, 1450)      # preview crop
SCALE = 0.45

day = np.array(Image.open(RENDER_DAY).convert("RGB")).astype(float)
BASE = {}
for (x, y) in CELLS:
    cx, cy = cell_center(x, y)
    cx, cy = int(round(cx)), int(round(cy))
    BASE[(x, y)] = np.median(day[cy - 6:cy + 7, cx - 6:cx + 7].reshape(-1, 3), axis=0)

# background: night render with "switched off" cells
night = Image.open(RENDER_NIGHT).convert("RGB")
_bg = night.copy(); _d = ImageDraw.Draw(_bg)
for c in CELLS:
    _d.polygon(cell_quad(*c, inset=0.0), fill=tuple(int(v) for v in OFF))
BG_FULL = _bg
MASK = Image.new("L", night.size, 0); _dm = ImageDraw.Draw(MASK)
for c in CELLS:
    _dm.polygon(cell_quad(*c, inset=0.07), fill=255)

# ---------------- colour tools ----------------
def mix(a, b, t):
    t = max(0.0, min(1.0, t)); return a * (1 - t) + b * t

def dim(c, k):                      # brightness in "diffuser" space: k=0 -> off
    return mix(OFF, c, k)

def smooth(t): t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)

def rnd(c, salt=0):
    return random.Random(c[0] * 131 + c[1] * 7919 + salt * 104729).random()

FIRE = [(0.00, (255, 255, 255)), (0.18, (255, 246, 170)), (0.40, (255, 190, 40)),
        (0.65, (255, 95, 10)), (0.85, (170, 25, 5)), (1.00, (26, 28, 30))]
def fire(t):
    t = max(0.0, min(1.0, t))
    for (t0, c0), (t1, c1) in zip(FIRE, FIRE[1:]):
        if t <= t1:
            return mix(np.array(c0, float), np.array(c1, float), (t - t0) / (t1 - t0))
    return OFF.copy()


# ---------------- animations: f(c, t_s) -> displayed colour ----------------
def eyes_closed(c, k):
    """Eyelid: k=0 open, k=1 closed. Eyes (rows 2-3) covered from the top."""
    x, y = c
    if c in EYES:
        row = y - 2                         # 0 top, 1 bottom
        if k > (row + 0.5) / 2:
            return True
    return False

LID = BASE[(2, 1)] * 0.5 + BASE[(3, 1)] * 0.5

def a_mruganie(c, t):
    # 4 s: blink at 1.0 s, double blink at 3.0 s
    k = 0.0
    for t0 in (1.0, 3.0, 3.35):
        d = abs(t - t0)
        k = max(k, 1 - d / 0.12)
    if eyes_closed(c, k):
        return mix(BASE[c], LID, 1.0)
    return BASE[c]

def a_oddychanie(c, t):
    # 5 s: brightness 25% -> 100%, face and claws stay dark, a slight wave from feet to head
    ph = 2 * math.pi * (t / 5.0) - c[1] * 0.08
    k = 0.25 + 0.75 * (0.5 - 0.5 * math.cos(ph)) ** 1.4
    if c in FACE:
        return dim(BASE[c], 0.9)
    return dim(BASE[c], k)

SHADES = [BASE[c] for c in CELLS if c not in FACE and c not in CLAWS]
def a_tekstura(c, t):
    # 6 s loop: every pixel now and then smoothly changes its shade of green (like a mob texture)
    if c in FACE or c in CLAWS:
        return BASE[c]
    period = 6.0
    n = 3                                      # 3 changes per loop
    off = rnd(c, 1) * period
    u = ((t + off) % period) / period * n
    i = int(u); f = u - i
    seq = [SHADES[int(rnd(c, 10 + j % n) * len(SHADES))] for j in range(n + 1)]
    seq[0] = seq[n] = BASE[c]                  # the loop closes on the base colour
    return mix(seq[i], seq[i + 1], smooth((f - 0.6) / 0.4))

def hiss_level(t, t0, t1):
    """White flashing like a hiss: faster and brighter."""
    if t < t0 or t > t1: return 0.0
    u = (t - t0) / (t1 - t0)
    phase = 2 * math.pi * (1.2 * u + 3.0 * u * u) * 2.2     # speeds up
    return (0.5 - 0.5 * math.cos(phase)) * (0.45 + 0.55 * u)

def a_syczenie(c, t):
    # 3 s loop: 3 rising white flashes, then a moment of calm
    u = t % 3.0
    k = 0.0
    if u < 2.2:
        n = u / 2.2 * 3
        k = (math.sin(math.pi * (n % 1))) ** 2 * (0.4 + 0.2 * int(n))
    col = BASE[c]
    if c in FACE:                               # the face whitens less - stays readable
        k *= 0.35
    return mix(col, WHITE, k)

EXPL_C = (4.5, 11.0)                            # explosion centre (middle of the body)
def a_wybuch(c, t):
    # 9 s: calm -> hiss -> flash -> fireball -> smoke -> darkness -> rebuild
    x, y = c
    col = BASE[c]
    if t < 1.2:
        return col
    if t < 3.6:                                 # hiss
        k = hiss_level(t, 1.2, 3.6)
        if c in FACE: k *= 0.5
        return mix(col, WHITE, k)
    if t < 3.75:                                # flash
        return WHITE
    d = math.hypot(x + 0.5 - EXPL_C[0], (y + 0.5 - EXPL_C[1]) * 0.8)
    if t < 5.4:                                 # fireball grows and cools
        u = (t - 3.75) / 1.65
        R = 1.5 + 14 * (1 - (1 - u) ** 2)
        heat = d / R + u * 0.55 + (rnd(c, int(t * 12)) - 0.5) * 0.25
        if d > R:
            heat = 1.0
        return fire(heat)
    if t < 6.6:                                 # smoke and glowing sparks
        u = (t - 5.4) / 1.2
        r = rnd(c, int(t * 8))
        smoke = np.array([70, 66, 62], float) * (1 - u) * (0.5 + 0.5 * r)
        if rnd(c, 99) < 0.12 and r > 0.4:
            return mix(fire(0.6 + 0.35 * u), OFF, u)
        return mix(OFF, smoke + OFF, 1.0) if u < 1 else OFF
    if t < 7.3:
        return OFF
    # rebuild: pixels light up from feet to head, with random spread
    u = (t - 7.3) / 1.5
    thr = (H - 1 - y) / (H - 1) * 0.8 + rnd(c, 5) * 0.2
    return dim(col, smooth((u - thr) / 0.15))

def a_naladowany(c, t):
    # 4 s: "charged creeper" - a blue electric glow flows diagonally
    x, y = c
    base = dim(BASE[c], 0.55)
    if c in FACE:
        return dim(BASE[c], 0.8)
    s = (x * 0.9 + y * 0.6 - t / 4.0 * 2 * 7.2)
    band = (0.5 + 0.5 * math.cos(2 * math.pi * s / 7.2)) ** 6
    band2 = (0.5 + 0.5 * math.cos(2 * math.pi * (x * -0.7 + y * 0.5 + t / 4.0 * 2 * 6.0) / 6.0)) ** 8
    spark = 1.0 if rnd(c, int(t * 15)) > 0.985 else 0.0
    k = min(1.0, band * 0.9 + band2 * 0.6 + spark)
    blue = np.array([90, 200, 255], float)
    return mix(base, mix(blue, WHITE, spark * 0.6), k)

def a_test_tasmy(c, t):
    # 6.6 s: a "snake" runs along the strip from LED 0 to 147 (rainbow colour by LED number), then a pause.
    # On the lamp, after uploading the GIF, the snake must move exactly as in the preview - otherwise
    # the soldering order does not match ledmap.json.
    i = PIDX[c]
    head = t * 25.0                              # 25 LEDs/s
    base = dim(BASE[c], 0.12)
    if i == 0 and (t * 4) % 1 < 0.5:             # the first LED blinks white (start)
        base = mix(base, WHITE, 0.6)
    d = head - i
    if 0 <= d < 10:
        r, g, b = colorsys.hsv_to_rgb(i / 148 * 0.83, 0.85, 1.0)
        return mix(base, np.array([r, g, b]) * 255, (1 - d / 10) ** 1.5)
    return base


# ---------------- animations added 2026-12-09 ----------------
FOOT_L = {(x, y) for x in range(0, 3) for y in range(17, 20)}     # left foot (looking at the front)
FOOT_R = {(x, y) for x in range(7, 10) for y in range(17, 20)}     # right foot

def _step(c, t, steps, amp=lambda k: 1.0):
    """Shared by the stomping ones: steps = list of (time, 'L'/'R'). Returns extra brightness 0..1."""
    x, y = c
    k = 0.0
    for n, (t0, side) in enumerate(steps):
        dt = t - t0
        if dt < 0 or dt > 1.2:
            continue
        a = amp(n)
        foot = FOOT_L if side == "L" else FOOT_R
        if c in foot:                                   # the foot flashes and fades
            k = max(k, a * math.exp(-dt / 0.35))
        if y < 17 and 2 <= x <= 7:                      # wave up through the body and head
            front = 17 - dt * 20.0                      # 20 rows/s
            k = max(k, a * 0.85 * math.exp(-((y - front) / 1.3) ** 2) * (1 - dt / 1.2))
    return k

def a_tupanie(c, t):
    # 4 s: a step every 0.5 s, alternating feet (right, left...), after each step a wave through the body
    steps = [(i * 0.5 - 4.0 * r, "R" if i % 2 == 0 else "L") for r in (0, 1) for i in range(8)]
    k = _step(c, t, steps)
    if c in FACE:
        return dim(BASE[c], 0.9)
    base = dim(BASE[c], 0.4)
    light = mix(BASE[c] * 1.4, np.array([225, 255, 195], float), 0.55)
    return mix(base, np.clip(light, 0, 255), k)

def a_dzwiek_podglad(c, t):
    # only a preview of the AudioReactive mode: simulated 120 BPM beat of varying strength
    steps = [(i * 0.5 - 4.0 * r, "R" if i % 2 == 0 else "L") for r in (0, 1) for i in range(8)]
    amps = [1.0, 0.45, 0.8, 0.3, 1.0, 0.6, 0.9, 0.35]
    k = _step(c, t, steps, amp=lambda n: amps[n % 8])
    if c in FACE:
        return dim(BASE[c], 0.9)
    base = dim(BASE[c], 0.35)
    light = mix(BASE[c] * 1.4, np.array([225, 255, 195], float), 0.55)
    return mix(base, np.clip(light, 0, 255), k)

EYE_GLOW = np.array([150, 255, 120], float)
def a_skradanie(c, t):
    # 8 s: normal -> darkness climbs from feet to head -> only the eyes glow -> sudden flash
    x, y = c
    col = BASE[c]
    if t < 1.0 or t >= 6.6:
        return col
    if t < 6.0:
        line = H - (t - 1.0) / 3.0 * (H + 1)            # darkness reaches the top in 4.0 s
        k = smooth((y - line) / 2.0)                    # 1 = dark
        if c in EYES:
            g = smooth((t - 2.5) / 1.5) * (0.75 + 0.25 * math.sin(2 * math.pi * t * 1.3))
            return mix(dim(col, 1 - k), EYE_GLOW, g)
        return dim(col, 1 - k)
    u = (t - 6.0) / 0.6                                 # flash: white -> base colour
    return mix(WHITE, col, smooth(u))

RAIN = np.array([70, 140, 255], float)
def a_deszcz(c, t):
    # 6 s loop: blue drops run down the whole figure, the face stays green
    x, y = c
    if c in FACE:
        return BASE[c]
    base = BASE[c] if y < 8 else dim(BASE[c], 0.55)
    k = 0.0
    for d in range(2):                                  # 2 drops per column per loop (+ offset)
        per = 6.0 / (2 + (x * 7 + d) % 2)               # 3 s or 2 s - the 6 s loop closes
        ph = (rnd((x, d), 3) * per + t) % per
        head = ph / per * (H + 6) - 3                   # from above the head to below the feet
        dist = head - y
        if 0 <= dist < 3.5:
            k = max(k, (1 - dist / 3.5) ** 1.6)
    return mix(base, RAIN, k * (0.6 if y < 8 else 0.9))

ZASYP_TEMPO = 0.7                               # 30% slower

def a_zasypianie(c, t):
    # ~19 s loop: two heavy blinks, the eyes close, the creeper dims (but does not go off),
    # sleeps for a moment, then slowly returns to full brightness and opens its eyes
    t = t * ZASYP_TEMPO
    lid = 0.0
    for t0, w in ((1.5, 0.25), (3.2, 0.4)):
        lid = max(lid, 1 - abs(t - t0) / w)
    lid = max(lid, smooth((t - 4.6) / 1.2) * (1 - smooth((t - 11.8) / 1.0)))
    col = BASE[c]
    if eyes_closed(c, lid):
        col = LID
    LOW = 0.4                                            # not going down to zero = no flicker
    k = 1.0 - (1 - LOW) * smooth((t - 5.0) / 4.0) * (1 - smooth((t - 10.0) / 2.8))
    if c in FACE and c not in EYES:
        k *= 0.9
    return dim(col, k)

def a_zasypianie_noc(c, t):
    # night version (5% brightness): no dimming, because at such low brightness
    # the LEDs have no intermediate shades and flicker. Only the eyelids: blinks, sleep, opening.
    t = t * ZASYP_TEMPO
    lid = 0.0
    for t0, w in ((1.5, 0.25), (3.2, 0.4)):
        lid = max(lid, 1 - abs(t - t0) / w)
    lid = max(lid, smooth((t - 4.6) / 1.2) * (1 - smooth((t - 11.8) / 1.0)))
    col = BASE[c]
    if eyes_closed(c, lid):
        col = LID
    return col

# English names for the preview files (the WLED GIF names in wled_gif/ stay as they are on the lamp)
EN = {"wybuch": "explosion", "syczenie": "hiss", "mruganie": "blink", "oddychanie": "breathing", "tekstura": "texture",
      "naladowany": "charged", "test_tasmy": "strip_test", "tupanie": "stomping", "skradanie": "sneaking", "deszcz": "rain",
      "dzwiek": "sound", "zasypianie": "falling_asleep", "zasypianie_noc": "falling_asleep_night"}

ANIMS = [
    # file name, function, length [s], title
    ("wybuch", a_wybuch, 9.0, "Syczenie i wybuch"),
    ("syczenie", a_syczenie, 3.0, "Syczenie (petla)"),
    ("mruganie", a_mruganie, 4.0, "Mruganie"),
    ("oddychanie", a_oddychanie, 5.0, "Oddychanie"),
    ("tekstura", a_tekstura, 6.0, "Tekstura w ruchu"),
    ("naladowany", a_naladowany, 4.0, "Naladowany creeper"),
    ("test_tasmy", a_test_tasmy, 6.6, "Test kolejnosci tasmy"),
    ("tupanie", a_tupanie, 4.0, "Tupanie"),
    ("skradanie", a_skradanie, 8.0, "Skradanie"),
    ("deszcz", a_deszcz, 6.0, "Deszcz"),
    ("zasypianie", a_zasypianie, 13.0 / ZASYP_TEMPO, "Zasypianie"),
    ("zasypianie_noc", a_zasypianie_noc, 13.0 / ZASYP_TEMPO, "Zasypianie (noc, bez przygasania)"),
    ("dzwiek", a_dzwiek_podglad, 4.0, "Reakcja na dzwiek (podglad)"),
]
PREVIEW_ONLY = {"dzwiek"}                     # no WLED GIF (this is an AudioReactive preset)


def strip_diagram(path):
    """Diagram: LED numbers and the strip path (looking at the lamp front)."""
    S, M = 46, 40
    im = Image.new("RGB", (W * S + 2 * M + 170, H * S + 2 * M), (250, 250, 247))
    d = ImageDraw.Draw(im)
    ctr = lambda c: (M + c[0] * S + S / 2, M + c[1] * S + S / 2)
    for c in CELLS:
        x0, y0 = M + c[0] * S, M + c[1] * S
        fill = (205, 235, 195) if c[1] >= 8 else (190, 220, 245)
        d.rectangle([x0 + 2, y0 + 2, x0 + S - 2, y0 + S - 2], fill=fill, outline=(150, 150, 150))
    for a, b in zip(PHYS, PHYS[1:]):
        col = (220, 60, 40) if PIDX[b] == N_LOW else (40, 40, 40)
        w = 3 if PIDX[b] == N_LOW else 2
        d.line([ctr(a), ctr(b)], fill=col, width=w)
    for c in CELLS:
        x, y = ctr(c); i = PIDX[c]
        d.ellipse([x - 13, y - 10, x + 13, y + 10], fill=(255, 255, 255), outline=(90, 90, 90))
        d.text((x, y), str(i), fill=(0, 0, 0), anchor="mm")
    x0, y0 = ctr(PHYS[0]); d.ellipse([x0 - 16, y0 - 13, x0 + 16, y0 + 13], outline=(220, 60, 40), width=3)
    tx = M + W * S + 15
    for k, line in enumerate(["Patrzac na FRONT lampy", "(od tylu strony sa", "odwrocone!)", "",
                              "START: dioda 0,", "prawa stopa, dol", "",
                              "stopy + tulow: 0-83", "glowa: 84-147", "",
                              "czerwona linia:", "lewa stopa (83)", "-> prawa kolumna", "glowy (84)"]):
        d.text((tx, M + 10 + k * 18), line, fill=(30, 30, 30))
    im.save(path)



# ---------------- drawing frames ----------------
def preview_frame(colors):
    layer = Image.new("RGB", night.size, (0, 0, 0)); d = ImageDraw.Draw(layer)
    for c, col in colors.items():
        d.polygon(cell_quad(*c), fill=tuple(int(v) for v in np.clip(col, 0, 255)))
    img = BG_FULL.copy()
    img.paste(layer, (0, 0), MASK)
    # glow (only bright, saturated LEDs), goes slightly beyond the frame
    glow_src = Image.fromarray(np.clip((np.array(layer).astype(float) - 60) * 0.9, 0, 255).astype(np.uint8))
    small = glow_src.resize((night.size[0] // 8, night.size[1] // 8), Image.BILINEAR)
    glow = small.filter(ImageFilter.GaussianBlur(5)).resize(night.size, Image.BILINEAR)
    arr = np.array(img).astype(float) + np.array(glow).astype(float) * 0.55
    img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
    img = img.crop(CROP)
    return img.resize((int(img.width * SCALE), int(img.height * SCALE)), Image.LANCZOS)

def to_led(col):
    """Colour 'as seen through the diffuser' -> colour sent to the LED (more saturated, off = black)."""
    r, g, b = [v / 255 for v in np.clip(col, 0, 255)]
    h, s, v = colorsys.rgb_to_hsv(r, g, b)
    if v < 0.13 and s < 0.25:
        return (0, 0, 0)
    off_v = OFF.max() / 255
    v = max(0.0, (v - off_v) / (1 - off_v))
    s = min(1.0, s * 2.2) if s > 0.08 else s
    rr, gg, bb = colorsys.hsv_to_rgb(h, s, v)
    return (int(rr * 255), int(gg * 255), int(bb * 255))

def led_frame(colors):
    im = Image.new("RGB", (W, H), (0, 0, 0))
    for c, col in colors.items():
        im.putpixel(c, to_led(col))
    return im

def save_gif(frames, path, ms=MS):
    frames[0].save(path, save_all=True, append_images=frames[1:], duration=ms, loop=0,
                   optimize=False, disposal=1)

def main():
    os.makedirs(OUT_PV, exist_ok=True); os.makedirs(OUT_W, exist_ok=True)
    strip_diagram(os.path.join(HERE, "strip_order.png"))
    sheets = []
    allpv = []
    only = set(sys.argv[1:])
    for name, fn, dur, title in ANIMS:
        if only and name not in only:
            continue
        n = int(round(dur * FPS))
        pv, led = [], []
        for i in range(n):
            t = i / FPS
            colors = {c: fn(c, t) for c in CELLS}
            pv.append(preview_frame(colors)); led.append(led_frame(colors))
        save_gif([f.convert("P", palette=Image.ADAPTIVE, colors=96) for f in pv],
                 os.path.join(OUT_PV, f"anim_{EN.get(name, name)}.gif"))
        if name not in PREVIEW_ONLY:
            save_gif(led, os.path.join(OUT_W, f"{name}.gif"))
        if shutil.which("ffmpeg"):
            tmp = os.path.join(OUT_PV, "_tmp"); os.makedirs(tmp, exist_ok=True)
            for i, f in enumerate(pv * (2 if dur < 5 else 1)):
                f.save(os.path.join(tmp, f"{i:04d}.png"))
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i",
                            os.path.join(tmp, "%04d.png"), "-vf", "pad=ceil(iw/2)*2:ceil(ih/2)*2",
                            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20",
                            os.path.join(OUT_PV, f"anim_{EN.get(name, name)}.mp4")], check=True)
            shutil.rmtree(tmp)
        # frames
        picks = [int(n * k) for k in (0.1, 0.3, 0.5, 0.7, 0.9)]
        if name == "wybuch":
            picks = [int(t * FPS) for t in (0.5, 3.3, 3.7, 4.3, 5.0, 6.0, 8.2)]
        if name in ("tupanie", "dzwiek"):
            picks = [int(t * FPS) for t in (0.05, 0.2, 0.55, 0.7, 1.05)]
        if name == "skradanie":
            picks = [int(t * FPS) for t in (0.5, 2.5, 3.5, 4.6, 5.5, 6.05, 7.0)]
        if name == "zasypianie":
            picks = [int(t / ZASYP_TEMPO * FPS) for t in (0.5, 3.2, 6.0, 9.5, 11.0, 12.9)]
        sheet = Image.new("RGB", (pv[0].width * len(picks), pv[0].height), (14, 15, 20))
        for j, p in enumerate(picks):
            sheet.paste(pv[p], (j * pv[0].width, 0))
        sheet.save(os.path.join(OUT_PV, f"frames_{EN.get(name, name)}.png"))
        print(name, n, "frames")

if __name__ == "__main__":
    main()
