"""Cripolampa - jednorozec: wizualizacja dwoch wersji (bez modelu 3D).
Zalozenia jak lampa-creeper: piksel 16,7 mm (tasma WS2812B 60 LED/m), glebokosc 40 mm,
front przezroczysty (PETG naturalny) z delikatna czarna siatka 0,8 mm, czarny kontur 10 mm.

 A - "siatka":  cala sylwetka na jednej prostej siatce, tasma w pionowych kolumnach.
 B - "katy":    tulow na prostej siatce, a glowa, szyja, rog, nogi i ogon to osobne
                prostokatne segmenty z wlasna siatka, odchodzace od tulowia pod katem.
                Tasma ciety na odcinki (jedna kolumna segmentu = jeden odcinek),
                odcinki laczone przewodami.

Uruchomienie: python3 jednorozec.py   (wymaga Pillow i shapely)
Wynik: PNG w out_A/ i out_B/ oraz dane.json.
"""
import os, json, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
from shapely.geometry import Polygon, box
from shapely.ops import unary_union
from shapely import affinity

HERE = os.path.dirname(os.path.abspath(__file__))
P = 1000 / 60; FRAME = 10.0; DEPTH = 40.0; LINE = 0.8
GAP = 4.0     # min. odstep pikseli sasiednich segmentow (przegroda), wersja B

COL = {
    'W': (255, 246, 250), 'S': (214, 196, 240), 's': (176, 156, 222),
    'h': (255, 214, 90), 'H': (255, 170, 40), 'E': (40, 30, 90), 'N': (255, 140, 180),
    'F': (170, 140, 220), 'f': (120, 95, 185),
    'R': (255, 70, 90), 'O': (255, 150, 50), 'Y': (255, 225, 60), 'G': (90, 220, 120),
    'B': (70, 160, 255), 'V': (170, 90, 255),
}
NAMES = {'W': 'biel (cialo)', 'S': 'lawenda (cien)', 's': 'lawenda ciemna (dalsze nogi)',
         'h': 'zloty (rog)', 'H': 'pomaranczowe zloto (rog)', 'E': 'oko: granat, b. ciemno',
         'N': 'roz (chrapy)', 'F': 'fiolet (kopyta)', 'f': 'ciemny fiolet (dalsze kopyta)',
         'R': 'grzywa/ogon: czerwien', 'O': 'grzywa/ogon: pomarancz', 'Y': 'grzywa/ogon: zolty',
         'G': 'grzywa/ogon: zielen', 'B': 'grzywa/ogon: niebieski', 'V': 'grzywa/ogon: fiolet'}
ORDER = "WSsENhHFfROYGBV"


class Seg:
    """Prostokatny segment z wlasna siatka. art: wiersze od gory, '.' = brak piksela.
    Uklad lokalny: x w prawo, y w dol (mm). Polozenie: punkt lokalny `pivot` trafia
    w punkt globalny `at`, obrot o `ang` stopni (dodatni = zgodnie z zegarem na obrazku)."""
    def __init__(self, name, art, ang=0.0, pivot=(0, 0), at=(0, 0)):
        self.name, self.art, self.ang = name, art, ang
        self.pivot, self.at = pivot, at
        self.rows, self.cols = len(art), len(art[0])
        assert all(len(r) == self.cols for r in art), name
        self.pix = {(r, c): ch for r, row in enumerate(art) for c, ch in enumerate(row) if ch != '.'}

    def g(self, x, y):           # lokalny punkt (mm) -> globalny
        a = math.radians(self.ang)
        dx, dy = x - self.pivot[0], y - self.pivot[1]
        return (self.at[0] + dx * math.cos(a) - dy * math.sin(a),
                self.at[1] + dx * math.sin(a) + dy * math.cos(a))

    def cell_poly(self, r, c, inset=0.0):
        x0, y0 = c * P + inset, r * P + inset
        x1, y1 = (c + 1) * P - inset, (r + 1) * P - inset
        return Polygon([self.g(x0, y0), self.g(x1, y0), self.g(x1, y1), self.g(x0, y1)])

    def center(self, r, c):
        return self.g((c + .5) * P, (r + .5) * P)

    def poly(self):
        return unary_union([self.cell_poly(r, c) for (r, c) in self.pix])


def frame_poly(segs):
    cells = unary_union([s.poly() for s in segs])
    fr = cells.buffer(FRAME, join_style=2, mitre_limit=2)
    if fr.geom_type == 'MultiPolygon':
        fr = unary_union(fr).convex_hull  # nie powinno sie zdarzyc
    return Polygon(fr.exterior)          # bez otworow


# ---------------- WERSJA A: jedna prosta siatka ----------------
ART_A = [
    "..................h.",
    ".................hH.",
    "............RO.WhH..",
    "...........ROYWWWW..",
    "..........ROYGWWEWW.",
    "..........OYGBWWWWWW",
    ".........ROYGBWWWWWN",
    ".........OYGBWWWSSS.",
    "........ROYGWWWW....",
    "..RO....OYGBWWWW....",
    ".ROY.WWWYGBWWWWW....",
    "ROYG.WWWWWWWWWWWS...",
    "OYGBWWWWWWWWWWWWS...",
    "YGB.SWWWWWWWWWWWS...",
    "GBV..SWWSSSSWWWSS...",
    "BV...WW.ss..WW.ss...",
    "V....WW.ss..WW.ss...",
    ".....WW.ss..WW.ss...",
    ".....FF.ff..FF.ff...",
]
def version_A():
    return [Seg("A", ART_A)]


# ---------------- WERSJA A80: ok. 20% mniejsza, siatka 16 x 15 ----------------
ART_A80 = [
    ".............h..",
    "............hH..",
    "........RO.WH...",
    ".......ROYWWWW..",
    "......ROYGWWEWW.",
    "......OYGBWWWWWW",
    ".....ROYGWWWWWWN",
    ".....OYGBWWWSSS.",
    ".RO.ROYGWWWW....",
    "ROY..YGBWWWW....",
    "OYG.WWWWWWWWS...",
    "YGBWWWWWWWWWS...",
    "GBV.SWWSSSWWS...",
    "BV..WW.s.WW.s...",
    "V...FF.f.FF.f...",
]
def version_A80():
    return [Seg("A80", ART_A80)]


# ---------------- WERSJA B: segmenty pod katem ----------------
def version_B():
    T = Seg("Tulow", [
        "WWWWWWWWW",
        "WWWWWWWWW",
        "WWWWWWWWW",
        "SWWSSSSWS",
    ])
    tw, th = T.cols * P, T.rows * P
    segs = [T]
    # szyja: 3 x 4, lewa kolumna = grzywa, pochylona do przodu
    neck = Seg("Szyja", ["RWW", "OWW", "YWW", "GWW"], ang=28,
               pivot=(3 * P, 4 * P), at=(tw - 0.2 * P, -GAP))
    segs.append(neck)
    # glowa: 5 x 3, pyskiem w prawo, lekko w dol
    head = Seg("Glowa", ["VBWWW.", "BWWEWW", "WWWWWN"], ang=14,
               pivot=(0, 3 * P), at=neck.g(0, -GAP))
    segs.append(head)
    # rog: 1 x 3, z czola do gory i do przodu
    horn = Seg("Rog", ["h", "H", "H"], ang=32,
               pivot=(P, 3 * P), at=head.g(4.4 * P, -GAP))
    segs.append(horn)
    # ucho: 1 x 1 za rogiem
    ear = Seg("Ucho", ["W"], ang=14, pivot=(0, P), at=head.g(2.0 * P, -GAP))
    segs.append(ear)
    # nogi 2 x 5 (blizsze biale, dalsze ciemniejsze), pivot w gornym narozu, ktory opada
    def leg(name, x0, ang, near):
        art = ["WW", "WW", "WW", "WW", "FF"] if near else ["ss", "ss", "ss", "ss", "ff"]
        if ang >= 0:
            return Seg(name, art, ang, pivot=(0, 0), at=(x0, th + GAP))
        return Seg(name, art, ang, pivot=(2 * P, 0), at=(x0 + 2 * P, th + GAP))
    segs += [leg("Noga tylna dalsza", 0.0 * P, 24, False),
             leg("Noga tylna blizsza", 2.3 * P, 6, True),
             leg("Noga przednia dalsza", 4.9 * P, -6, False),
             leg("Noga przednia blizsza", 7.0 * P, -28, True)]
    # ogon: 2 x 6, teczowe pasy, zwisa do tylu
    tail = Seg("Ogon", ["RR", "OO", "YY", "GG", "BB", "VV"], ang=38,
               pivot=(2 * P, 0), at=(-GAP, 0.15 * P))
    segs.append(tail)
    return segs


# ---------------- tasma: odcinki i kolejnosc ----------------
def strip_runs(seg):
    """Odcinki tasmy w segmencie: ciagle odcinki w lokalnych kolumnach."""
    runs = []
    for c in range(seg.cols):
        cur = []
        for r in range(seg.rows):
            if (r, c) in seg.pix:
                cur.append((r, c))
            elif cur:
                runs.append(cur); cur = []
        if cur: runs.append(cur)
    return runs

def chain(segs, order):
    """Kolejnosc diod: segmenty w zadanej kolejnosci, w segmencie pionowa serpentyna,
    poczatek wybrany najblizej konca poprzedniego segmentu."""
    by = {s.name: s for s in segs}
    path, pieces, prev = [], [], None
    for name in order:
        s = by[name]
        runs = strip_runs(s)
        best = None
        for rev_cols in (False, True):
            rr = runs[::-1] if rev_cols else runs
            for start_down in (True, False):
                seq, down = [], start_down
                for run in rr:
                    seq.append(run if down else run[::-1]); down = not down
                first = s.center(*seq[0][0])
                d = 0 if prev is None else math.dist(prev, first)
                if best is None or d < best[0]:
                    best = (d, seq)
        for run in best[1]:
            pieces.append((s.name, len(run), [s.center(*p) for p in run]))
            path += [s.center(*p) for p in run]
        prev = path[-1]
    return path, pieces


# ---------------- rysowanie ----------------
S = 3.0
def font(sz, bold=False):
    return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf' % ('-Bold' if bold else ''), sz)

def mix(a, b, t): return tuple(int(a[i] * (1 - t) + b[i] * t) for i in range(3))

class Canvas:
    def __init__(self, segs, pad=30):
        self.segs = segs
        self.frame = frame_poly(segs)
        x0, y0, x1, y1 = self.frame.bounds
        self.bounds = (x0, y0, x1, y1)
        self.ox, self.oy = -x0 + pad, -y0 + pad
        self.W, self.H = int((x1 - x0 + 2 * pad) * S), int((y1 - y0 + 2 * pad) * S)
    def pt(self, p, dx=0, dy=0): return ((p[0] + self.ox) * S + dx, (p[1] + self.oy) * S + dy)
    def pts(self, poly, dx=0, dy=0): return [self.pt(p, dx, dy) for p in poly.exterior.coords]

def mask_of(cv, poly, dx=0, dy=0, size=None):
    m = Image.new('L', size or (cv.W, cv.H), 0)
    ImageDraw.Draw(m).polygon(cv.pts(poly, dx, dy), fill=255)
    return m

def draw_cells(img, cv, mode, dx=0, dy=0):
    d = ImageDraw.Draw(img)
    lw = max(1, round(LINE * S))
    gcol = (8, 8, 9) if mode == 'night' else (25, 25, 27)
    for s in cv.segs:
        for (r, c), ch in s.pix.items():
            poly = s.cell_poly(r, c)
            pts = cv.pts(poly, dx, dy)
            if mode == 'off':
                d.polygon(pts, fill=(232, 230, 226))
                d.polygon(cv.pts(s.cell_poly(r, c, P / 2 - 2.5), dx, dy), fill=(214, 212, 208))
            elif mode == 'day':
                d.polygon(pts, fill=mix(COL[ch], (235, 232, 228), 0.18))
            elif mode == 'grid':
                d.polygon(pts, fill=COL[ch])
            else:
                core = COL[ch]
                d.polygon(pts, fill=mix(core, (0, 0, 0), 0.12))
                hot = Image.new('L', img.size, 0)
                ImageDraw.Draw(hot).polygon(cv.pts(s.cell_poly(r, c, 3.5), dx, dy), fill=150)
                bb = [int(min(p[0] for p in pts)) - 10, int(min(p[1] for p in pts)) - 10,
                      int(max(p[0] for p in pts)) + 10, int(max(p[1] for p in pts)) + 10]
                crop = hot.crop(bb).filter(ImageFilter.GaussianBlur(3 * S))
                img.paste(mix(core, (255, 255, 255), 0.55), (bb[0], bb[1]), crop)
            d.line(pts, fill=gcol, width=lw)

def lamp(cv, mode, bg):
    ox, oy = int(18 * S), int(12 * S)
    size = (cv.W + ox, cv.H + oy)
    img = Image.new('RGB', size, bg)
    if mode == 'night':
        glow = Image.new('RGB', size, (0, 0, 0)); g = ImageDraw.Draw(glow)
        for s in cv.segs:
            for (r, c), ch in s.pix.items():
                g.polygon(cv.pts(s.cell_poly(r, c), ox, oy), fill=mix((0, 0, 0), COL[ch], 0.9))
        glow = glow.filter(ImageFilter.GaussianBlur(22 * S))
        img = ImageChops.add(img, glow.point(lambda v: int(v * 1.6)))
    side = (14, 14, 16) if mode == 'night' else (38, 38, 40)
    fm = mask_of(cv, cv.frame, size=size)
    for i in range(24, 0, -1):
        img.paste(side, (int(ox * i / 24), int(oy * i / 24)), fm)
    img.paste((10, 10, 11) if mode == 'night' else (30, 30, 32), (0, 0), fm)
    draw_cells(img, cv, mode)
    return img

def titled(img, title, sub, bg, fg):
    m = 50
    out = Image.new('RGB', (img.width + 2 * m, img.height + 2 * m + 110), bg)
    out.paste(img, (m, m + 110))
    d = ImageDraw.Draw(out)
    d.text((m, 34), title, font=font(40, True), fill=fg)
    d.text((m, 86), sub, font=font(24), fill=mix(fg, bg, 0.35))
    return out

def dims(cv):
    x0, y0, x1, y1 = cv.bounds
    return x1 - x0, y1 - y0

def stats(segs, pieces):
    n = sum(len(s.pix) for s in segs)
    return n, len(pieces)

def side_panel(d, x, y, segs, pieces, extra):
    d.text((x, y), "Kolory diod", font=font(24, True), fill=(30, 30, 30)); y += 44
    cnt = {}
    for s in segs:
        for ch in s.pix.values(): cnt[ch] = cnt.get(ch, 0) + 1
    for ch in ORDER:
        if ch not in cnt: continue
        d.rectangle([x, y, x + 26, y + 26], fill=COL[ch], outline=(30, 30, 30))
        d.text((x + 40, y + 13), f"{NAMES[ch]}  ({cnt[ch]})", font=font(18), fill=(50, 50, 50), anchor='lm')
        y += 36
    y += 22
    n = sum(cnt.values())
    for i, line in enumerate([f"Diody WS2812B: {n}"] + extra +
                             [f"Tasma 60 LED/m: ok. {n / 60:.1f} m",
                              f"Prad max (biel 100%): {n * 0.06:.1f} A",
                              "Zasilacz 5 V 8 A, limit w WLED ok. 5 A"]):
        d.text((x, y), line, font=font(19, i == 0), fill=(40, 40, 40)); y += 32
    return y

def sheet_grid(cv, title, sub, pieces, extra, labels=False):
    m, top, panel = 120, 150, 560
    W, H = cv.W + 2 * m + panel, max(cv.H + top + m + 40, 1250)
    img = Image.new('RGB', (W, H), (250, 250, 248))
    d = ImageDraw.Draw(img)
    dx, dy = m, top
    # pomocnicza (wydluzona) siatka kazdego segmentu
    for s in cv.segs:
        if len(cv.segs) > 1 or True:
            for c in range(s.cols + 1):
                d.line([cv.pt(s.g(c * P, 0), dx, dy), cv.pt(s.g(c * P, s.rows * P), dx, dy)], fill=(220, 220, 220))
            for r in range(s.rows + 1):
                d.line([cv.pt(s.g(0, r * P), dx, dy), cv.pt(s.g(s.cols * P, r * P), dx, dy)], fill=(220, 220, 220))
    fr = Image.new('L', img.size, 0)
    ImageDraw.Draw(fr).polygon(cv.pts(cv.frame, dx, dy), fill=255)
    img.paste((40, 40, 42), (0, 0), fr)
    for s in cv.segs:
        for (r, c), ch in s.pix.items():
            d.polygon(cv.pts(s.cell_poly(r, c), dx, dy), fill=COL[ch], outline=(30, 30, 30))
    if labels:
        for i, s in enumerate(cv.segs):
            # etykieta segmentu: kat
            cx = sum(s.center(r, c)[0] for r, c in s.pix) / len(s.pix)
            cy = sum(s.center(r, c)[1] for r, c in s.pix) / len(s.pix)
            t = f"{s.cols}x{s.rows}" + (f"  {s.ang:+.0f}°" if s.ang else "")
            p = cv.pt((cx, cy), dx, dy)
            d.rounded_rectangle([p[0] - 52, p[1] - 15, p[0] + 52, p[1] + 15], 8, fill=(255, 255, 255), outline=(200, 40, 60))
            d.text(p, t, font=font(16, True), fill=(200, 40, 60), anchor='mm')
    else:
        s = cv.segs[0]; f = font(15)
        for c in range(s.cols):
            d.text(cv.pt(s.g((c + .5) * P, 0), dx, dy - 40), str(c + 1), font=f, fill=(90, 90, 90), anchor='mm')
        for r in range(s.rows):
            d.text(cv.pt(s.g(0, (r + .5) * P), dx - 45, dy), str(r + 1), font=f, fill=(90, 90, 90), anchor='mm')
    # wymiary
    x0, y0, x1, y1 = cv.bounds; wmm, hmm = dims(cv)
    dc = (200, 40, 60); fb = font(22, True)
    yy = cv.pt((0, y1), dx, dy)[1] + 40
    X0, X1 = cv.pt((x0, 0), dx, dy)[0], cv.pt((x1, 0), dx, dy)[0]
    d.line([X0, yy, X1, yy], fill=dc, width=2)
    for X in (X0, X1): d.line([X, yy - 12, X, yy + 12], fill=dc, width=2)
    d.text(((X0 + X1) / 2, yy + 24), f"{wmm:.0f} mm", font=fb, fill=dc, anchor='mm')
    xx = X1 + 40
    Y0, Y1 = cv.pt((0, y0), dx, dy)[1], cv.pt((0, y1), dx, dy)[1]
    d.line([xx, Y0, xx, Y1], fill=dc, width=2)
    for Y in (Y0, Y1): d.line([xx - 12, Y, xx + 12, Y], fill=dc, width=2)
    d.text((xx + 14, (Y0 + Y1) / 2), f"{hmm:.0f} mm", font=fb, fill=dc, anchor='lm')
    d.text((m, 40), title, font=font(36, True), fill=(30, 30, 30))
    d.text((m, 90), sub, font=font(20), fill=(90, 90, 90))
    side_panel(d, cv.W + m + 140, top + 20, cv.segs, pieces, extra)
    return img

def sheet_strip(cv, path, pieces, title, sub):
    m, top, panel = 120, 150, 620
    W, H = cv.W + 2 * m + panel, max(cv.H + top + m, 1250)
    img = Image.new('RGB', (W, H), (250, 250, 248))
    d = ImageDraw.Draw(img)
    dx, dy = m, top
    fr = Image.new('L', img.size, 0)
    ImageDraw.Draw(fr).polygon(cv.pts(cv.frame, dx, dy), fill=255)
    img.paste((70, 70, 72), (0, 0), fr)
    for s in cv.segs:
        for (r, c), ch in s.pix.items():
            d.polygon(cv.pts(s.cell_poly(r, c), dx, dy), fill=mix(COL[ch], (255, 255, 255), 0.55), outline=(60, 60, 60))
    # odcinki tasmy (ciagle) i przewody (przerywane)
    wire = (200, 40, 60); strip = (20, 20, 20)
    prev_end = None
    for i, (name, n, pts) in enumerate(pieces):
        P2 = [cv.pt(p, dx, dy) for p in pts]
        if prev_end is not None:
            a, b = prev_end, P2[0]
            L = math.dist(a, b); k = max(1, int(L / 12))
            for j in range(0, k, 2):
                t0, t1 = j / k, min(1, (j + 1) / k)
                d.line([(a[0] + (b[0] - a[0]) * t0, a[1] + (b[1] - a[1]) * t0),
                        (a[0] + (b[0] - a[0]) * t1, a[1] + (b[1] - a[1]) * t1)], fill=wire, width=4)
        if len(P2) > 1:
            d.line(P2, fill=strip, width=7)
        for q in P2:
            d.ellipse([q[0] - 7, q[1] - 7, q[0] + 7, q[1] + 7], fill=(255, 255, 255), outline=strip, width=3)
        prev_end = P2[-1]
    a = cv.pt(path[0], dx, dy)
    d.ellipse([a[0] - 14, a[1] - 14, a[0] + 14, a[1] + 14], fill=(30, 160, 80))
    d.text((a[0], a[1] - 30), "START (ESP32)", font=font(18, True), fill=(30, 140, 70), anchor='mm')
    e = cv.pt(path[-1], dx, dy)
    d.rectangle([e[0] - 11, e[1] - 11, e[0] + 11, e[1] + 11], fill=(30, 30, 30))
    d.text((m, 40), title, font=font(36, True), fill=(30, 30, 30))
    d.text((m, 90), sub, font=font(20), fill=(90, 90, 90))
    # tabela odcinkow
    x, y = cv.W + m + 80, top + 10
    d.line([x, y + 12, x + 40, y + 12], fill=strip, width=7)
    d.text((x + 55, y + 12), "odcinek tasmy (jedna kolumna)", font=font(18), fill=(40, 40, 40), anchor='lm'); y += 34
    for j in range(0, 4, 2): d.line([x + j * 10, y + 12, x + j * 10 + 10, y + 12], fill=wire, width=4)
    d.text((x + 55, y + 12), "przewod 3-zylowy (5V, DIN, GND)", font=font(18), fill=(40, 40, 40), anchor='lm'); y += 50
    summ = {}
    for name, n, _ in pieces:
        summ.setdefault(name, []).append(n)
    d.text((x, y), "Kolejnosc lancucha danych", font=font(22, True), fill=(30, 30, 30)); y += 38
    k = 1
    for name, ns in summ.items():
        d.text((x, y), f"{k}. {name}", font=font(18, True), fill=(40, 40, 40))
        d.text((x + 300, y), f"{sum(ns)} LED: " + "+".join(map(str, ns)), font=font(18), fill=(40, 40, 40))
        y += 30; k += 1
    y += 20
    n = sum(p[1] for p in pieces)
    d.text((x, y), f"Odcinkow tasmy: {len(pieces)}", font=font(19, True), fill=(40, 40, 40)); y += 30
    d.text((x, y), f"Polaczen przewodem: {len(pieces) - 1}", font=font(19), fill=(40, 40, 40)); y += 30
    d.text((x, y), f"Diod lacznie: {n}", font=font(19), fill=(40, 40, 40)); y += 30
    return img

def render(tag, segs, order, title_extra, labels):
    out = os.path.join(HERE, f"out_{tag}"); os.makedirs(out, exist_ok=True)
    cv = Canvas(segs)
    path, pieces = chain(segs, order)
    wmm, hmm = dims(cv)
    n = len(path)
    extra = title_extra
    name = {"A": "na prostej siatce", "A80": "mniejszy o 20%"}.get(tag, "segmenty pod katem")
    sheet_grid(cv, f"Jednorozec {tag}: {name}",
               f"{wmm:.0f} x {hmm:.0f} x 40 mm, piksel 16,7 mm, czarny kontur 10 mm, {n} diod",
               pieces, extra, labels).save(os.path.join(out, f"jednorozec_{tag}_siatka.png"))
    sheet_strip(cv, path, pieces, f"Jednorozec {tag}: odcinki tasmy i przewody",
                f"Tasma tnie sie miedzy diodami; kazda kolumna to osobny odcinek, polaczony przewodem z nastepnym",
                ).save(os.path.join(out, f"jednorozec_{tag}_tasma.png"))
    LB, DB = (232, 234, 238), (14, 15, 20)
    a = titled(lamp(cv, 'off', LB), "Za dnia, wylaczona", "Mleczny front z delikatna czarna siatka", LB, (30, 30, 30))
    b = titled(lamp(cv, 'day', LB), "Za dnia, wlaczona", "Obraz rysuja diody", LB, (30, 30, 30))
    c = titled(lamp(cv, 'night', DB), "Noca, swieci", "Poswiata na scianie", DB, (235, 235, 240))
    for im, nm in ((a, 'dzien_wylaczona'), (b, 'dzien_wlaczona'), (c, 'noc')):
        im.save(os.path.join(out, f"jednorozec_{tag}_{nm}.png"))
    sh = Image.new('RGB', (a.width * 3, a.height), LB)
    for i, im in enumerate((a, b, c)): sh.paste(im, (i * a.width, 0))
    sh.save(os.path.join(out, f"jednorozec_{tag}_porownanie.png"))
    summ = {}
    for nm_, k, _ in pieces: summ.setdefault(nm_, []).append(k)
    return dict(diody=n, szerokosc_mm=round(wmm), wysokosc_mm=round(hmm), glebokosc_mm=DEPTH,
                odcinki_tasmy=len(pieces), przewody=len(pieces) - 1, tasma_m=round(n / 60, 2),
                prad_max_A=round(n * 0.06, 1),
                segmenty={s.name: dict(siatka=f"{s.cols}x{s.rows}", kat=s.ang, diody=len(s.pix)) for s in segs},
                lancuch=summ)

def check_gaps(segs):
    bad = []
    for i, a in enumerate(segs):
        for b in segs[i + 1:]:
            dmin = a.poly().distance(b.poly())
            if dmin < GAP - 0.5:
                bad.append((a.name, b.name, round(dmin, 1)))
    return bad

if __name__ == '__main__':
    A = version_A(); B = version_B()
    print("kolizje B:", check_gaps(B))
    res = {}
    res['A'] = render('A', A, ["A"], ["Siatka 20 x 19, tasma w pionowych kolumnach"], False)
    orderB = ["Ogon", "Noga tylna dalsza", "Noga tylna blizsza", "Tulow", "Noga przednia dalsza",
              "Noga przednia blizsza", "Szyja", "Glowa", "Ucho", "Rog"]
    res['B'] = render('B', B, orderB, ["11 segmentow, kazdy z wlasna siatka"], True)
    json.dump(res, open(os.path.join(HERE, 'dane.json'), 'w'), indent=1, ensure_ascii=False)
    print(json.dumps(res, ensure_ascii=False, indent=1))
