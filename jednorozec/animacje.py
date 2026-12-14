"""Cripolampa - jednorozec: podglady animacji LED (GIF) dla wersji A i B.
Uruchomienie (w tym folderze): python3 animacje.py  -> out_A/anim_*.gif, out_B/anim_*.gif
"""
import os, math, colorsys, random
from PIL import Image, ImageDraw, ImageFilter, ImageChops, ImageFont
import jednorozec as J

J.S = 1.6                       # mniejsza skala dla GIF
S = J.S
FRAMES, MS = 48, 70
BG = (14, 15, 20)

def hsv(h, s=0.85, v=1.0):
    r, g, b = colorsys.hsv_to_rgb(h % 1.0, s, v)
    return (int(r * 255), int(g * 255), int(b * 255))

def scale(c, k): return tuple(max(0, min(255, int(v * k))) for v in c)
def mix(a, b, t): return J.mix(a, b, max(0.0, min(1.0, t)))

class Pix:
    pass

def pixels(tag, segs):
    out = []
    for s in segs:
        for (r, c), ch in s.pix.items():
            p = Pix(); p.seg, p.r, p.c, p.ch = s, r, c, ch
            p.x, p.y = s.center(r, c)
            p.leg, p.legrow = None, None
            if tag == 'A':
                groups = {5: 0, 6: 0, 8: 1, 9: 1, 12: 2, 13: 2, 15: 3, 16: 3}
                if r >= 15 and c in groups: p.leg, p.legrow = groups[c], r - 15
            elif s.name.startswith("Noga"):
                p.leg = ["Noga tylna dalsza", "Noga tylna blizsza", "Noga przednia dalsza",
                         "Noga przednia blizsza"].index(s.name); p.legrow = r
            p.tail = (tag == 'B' and s.name == "Ogon") or (tag == 'A' and c <= 4 and r >= 9)
            p.mane = p.ch in "ROYGBV" and not p.tail
            out.append(p)
    xs = [p.x for p in out]; ys = [p.y for p in out]
    for p in out:
        p.u = (p.x - min(xs)) / (max(xs) - min(xs)); p.v = (p.y - min(ys)) / (max(ys) - min(ys))
        p.rnd = random.Random(hash((p.seg.name, p.r, p.c)) & 0xffff).random()
    return out

def blink(p, t, col):
    if p.ch == 'E' and 0.40 < t < 0.46: return J.COL['S']
    return col

# --------- efekty: f(p, t) -> kolor; t w [0,1) zapetlone ----------
def ef_grzywa(p, t):
    if p.ch in "ROYGBV":
        return hsv(p.u * 0.9 - p.v * 0.9 - t)          # tecza plynie po grzywie i ogonie
    if p.ch in "hH":
        return scale(J.COL[p.ch], 0.8 + 0.2 * math.sin(2 * math.pi * t))
    return blink(p, t, J.COL[p.ch])

HORN = {}
def ef_iskra(p, t):
    hx, hy = HORN['xy']
    d = math.dist((p.x, p.y), (hx, hy)) / HORN['dmax']
    front = t * 1.6 - 0.15
    w = math.exp(-((d - front) / 0.07) ** 2)                 # fala blasku od rogu
    base = J.COL[p.ch]
    col = mix(base, (255, 225, 140) if p.ch not in "ROYGBV" else (255, 255, 255), w * 0.85)
    col = scale(col, 0.75 + 0.6 * w)
    tw = (t * 3 + p.rnd) % 1.0                                # iskierki
    if p.rnd > 0.72 and tw < 0.08:
        col = mix(col, (255, 255, 255), 1 - tw / 0.08)
    if p.ch in "hH":
        col = scale(mix(base, (255, 255, 220), 0.6 * (1 - min(1, t * 4))), 1.0 + 0.4 * (1 - min(1, t * 4)))
    return blink(p, t, col)

def ef_tecza(p, t):
    if p.ch == 'E': return blink(p, t, (30, 20, 60))
    return hsv(p.u * 0.8 + p.v * 0.2 - t, 0.7)

def ef_sen(p, t):
    k = 0.18 + 0.82 * (0.5 - 0.5 * math.cos(2 * math.pi * t))  # oddech
    base = J.COL[p.ch]
    if p.ch == 'E': base = J.COL['S']                          # oczy zamkniete
    col = mix(base, (120, 140, 255), 0.25)
    return scale(col, k)

def ef_galop(p, t):
    if p.leg is not None:
        phase = [0.0, 0.5, 0.5, 0.0][p.leg]                       # nogi po przekatnej w fazie
        w = math.sin(2 * math.pi * (2 * t + phase) - p.legrow * 0.9)
        k = 0.15 + 0.85 * max(0.0, w) ** 1.5
        col = J.COL[p.ch] if p.ch not in "sf" else J.COL['W' if p.ch == 's' else 'F']
        return scale(col, k)
    if p.ch in "ROYGBV":
        return hsv(p.u - p.v - 2 * t)                             # szybka tecza "na wietrze"
    return blink(p, t, J.COL[p.ch])

EFFECTS = [
    ("teczowa_grzywa", "Teczowa grzywa i ogon", ef_grzywa),
    ("magiczna_iskra", "Magiczna iskra z rogu", ef_iskra),
    ("teczowy_jednorozec", "Teczowy jednorozec", ef_tecza),
    ("galop", "Galop", ef_galop),
    ("sen", "Sen (lampka nocna)", ef_sen),
]

# ---------------- renderer klatek ----------------
class Renderer:
    def __init__(self, segs):
        self.cv = cv = J.Canvas(segs, pad=45)
        self.ox, self.oy = int(18 * S), int(12 * S)
        self.size = (cv.W + self.ox, cv.H + self.oy)
        fm = J.mask_of(cv, cv.frame, size=self.size)
        over = Image.new('RGBA', self.size, (0, 0, 0, 0))
        for i in range(16, 0, -1):
            over.paste((16, 16, 18, 255), (int(self.ox * i / 16), int(self.oy * i / 16)), fm)
        over.paste((9, 9, 10, 255), (0, 0), fm)
        self.over = over
        self.cells = []
        for s in segs:
            for (r, c), ch in s.pix.items():
                self.cells.append(((s.name, r, c), cv.pts(s.cell_poly(r, c)), cv.pts(s.cell_poly(r, c, 4.0)),
                                   cv.pts(s.cell_poly(r, c), self.ox, self.oy)))
        self.lw = max(1, round(J.LINE * S))

    def frame(self, cols):
        g = Image.new('RGB', self.size, (0, 0, 0)); gd = ImageDraw.Draw(g)
        for (key, pts, inner, shifted), col in zip(self.cells, cols):
            gd.polygon(shifted, fill=scale(col, 0.9))
        small = g.resize((self.size[0] // 4, self.size[1] // 4), Image.BILINEAR)
        small = small.filter(ImageFilter.GaussianBlur(22 * S / 4)).resize(self.size, Image.BILINEAR)
        img = ImageChops.add(Image.new('RGB', self.size, BG), small.point(lambda v: int(v * 1.7)))
        img.paste(self.over, (0, 0), self.over)
        d = ImageDraw.Draw(img)
        for (key, pts, inner, shifted), col in zip(self.cells, cols):
            d.polygon(pts, fill=scale(col, 0.82))
            d.polygon(inner, fill=mix(col, (255, 255, 255), 0.3))
            d.line(pts, fill=(8, 8, 9), width=self.lw)
        return img

def font(sz, bold=False): return J.font(sz, bold)

def label(img, title, sub):
    out = Image.new('RGB', (img.width, img.height + 70), BG)
    out.paste(img, (0, 70))
    d = ImageDraw.Draw(out)
    d.text((24, 14), title, font=font(24, True), fill=(235, 235, 240))
    d.text((24, 44), sub, font=font(15), fill=(150, 150, 160))
    return out

def run(tag, segs):
    out = os.path.join(J.HERE, f"out_{tag}")
    R = Renderer(segs)
    px = pixels(tag, segs)
    horn = [p for p in px if p.ch == 'h'][0]
    HORN['xy'] = (horn.x, horn.y)
    HORN['dmax'] = max(math.dist((p.x, p.y), HORN['xy']) for p in px)
    allframes = {}
    for key, name, fn in EFFECTS:
        frames = []
        for i in range(FRAMES):
            t = i / FRAMES
            frames.append(label(R.frame([fn(p, t) for p in px]), f"{tag}: {name}", "podglad animacji, noca"))
        allframes[key] = frames
        q = [f.quantize(colors=128, method=Image.Quantize.MEDIANCUT) for f in frames]
        q[0].save(os.path.join(out, f"anim_{tag}_{key}.gif"), save_all=True, append_images=q[1:],
                  duration=MS, loop=0, optimize=True)
    # zestawienie wszystkich (3 + 2)
    w, h = allframes[EFFECTS[0][0]][0].size
    sc = 0.6
    tw, th = int(w * sc), int(h * sc)
    grid = []
    for i in range(FRAMES):
        g = Image.new('RGB', (tw * 3, th * 2), BG)
        for k, (key, _, _) in enumerate(EFFECTS):
            g.paste(allframes[key][i].resize((tw, th), Image.LANCZOS), ((k % 3) * tw, (k // 3) * th))
        grid.append(g.quantize(colors=160, method=Image.Quantize.MEDIANCUT))
    grid[0].save(os.path.join(out, f"anim_{tag}_wszystkie.gif"), save_all=True, append_images=grid[1:],
                 duration=MS, loop=0, optimize=True)
    # klatki poglądowe PNG (po jednej z kazdej animacji)
    sheet = Image.new('RGB', (tw * 3, th * 2), BG)
    for k, (key, _, _) in enumerate(EFFECTS):
        sheet.paste(allframes[key][FRAMES // 3].resize((tw, th), Image.LANCZOS), ((k % 3) * tw, (k // 3) * th))
    sheet.save(os.path.join(out, f"anim_{tag}_kadry.png"))

if __name__ == '__main__':
    run('A', J.version_A())

