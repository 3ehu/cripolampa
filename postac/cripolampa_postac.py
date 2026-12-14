"""
Cripolampa - wariant "cala postac", na sciane (plaski, 40 mm), sylwetka wg obrazka referencyjnego.

Sylwetka na siatce pikseli 10 x 20 (piksel 16,7 mm = pasek 60 LED/m):
  glowa 8 x 8, tulow 6 x 12 (wezszy o 1 kolumne z kazdej strony),
  stopy 3 x 3 na dole, wystajace o 2 kolumny na boki poza tulow.
Front w calosci przezroczysty (PETG naturalny), czarny jest tylko zewnetrzny kontur (rama).
Twarz, tekstura, pazury stop i efekty (wybuch) rysuja diody WS2812B w pionowych kolumnach.
Druk w 2 segmentach: glowa oraz tulow ze stopami (oba mieszcza sie na stole 256 mm).

Uruchomienie:  python3 cripolampa_postac.py
Wynik: out/  - STEP (zlozenie do Fusion 360 + kazda czesc), STL do druku, ledmap.json dla WLED.
"""
import os
import json
import cadquery as cq

# ---------------- PARAMETRY ----------------
P = 1000 / 60
NG, ROWS = 10, 20        # siatka sylwetki: kolumny g = 0..9, wiersze r = 0..19 (od gory)
HEAD_ROWS = 8
BODY_G = (2, 7)          # kolumny tulowia (wlacznie)
HEAD_G = (1, 8)
FOOT_ROWS = 3
FOOT_G = ((0, 2), (7, 9))

DEPTH = 40.0
LIP = 2.0
MARGIN = 5.0             # kolnierz zachodzi na front
WALL = 5.0               # kontur = MARGIN + WALL = 10 mm
FRONT_T = 1.6
GRID = True
PART_T = 1.2
LEDPLATE_T = 2.4
BACK_T = 3.0
CLR = 0.1
STRIP_W = 10.6
STRIP_D = 0.6
BOSS_W, BOSS_L = 7.0, 12.0
INSERT_HOLE, INSERT_DEPTH = 4.2, 5.0
DOWEL = 3.1
LINE_W = 0.8             # delikatna czarna siatka pikseli na froncie (2 sciezki dyszy 0,4)
LINE_D = 0.4             # wtopiona w lico frontu na 2 warstwy (front drukowany licem do stolu)

Z_FRONT = LIP
Z_GRID = Z_FRONT + FRONT_T
Z_BACK = DEPTH - BACK_T
CAVITY_BACK = 7.0
Z_LED = Z_BACK - CAVITY_BACK - LEDPLATE_T
GRID_DEPTH = Z_LED - Z_GRID
Z_WIRE = Z_LED + LEDPLATE_T + CAVITY_BACK / 2

HEAD = {(r, g) for r in range(HEAD_ROWS) for g in range(HEAD_G[0], HEAD_G[1] + 1)}
LOWER = {(r, g) for r in range(HEAD_ROWS, ROWS) for g in range(BODY_G[0], BODY_G[1] + 1)}
for g0, g1 in FOOT_G:
    LOWER |= {(r, g) for r in range(ROWS - FOOT_ROWS, ROWS) for g in range(g0, g1 + 1)}
JOINT_Y = (ROWS - HEAD_ROWS) * P      # wysokosc laczenia glowa / tulow


def gx(g):                # lewa krawedz kolumny g
    return (g - NG / 2) * P


def ry(r):                # dolna krawedz wiersza r (glowa uniesiona o kontur nad tulowiem)
    return (ROWS - 1 - r) * P + (MARGIN + WALL if r < HEAD_ROWS else 0.0)


def rect(x0, x1, y0, y1, z0, z1):
    return (cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0)
            .translate(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)))


def region(mask, m, z0, z1, joint_top=None):
    """Bryla: piksele z maski powiekszone o m na zewnetrznych krawedziach.
    joint_top = powiekszenie gornej krawedzi na laczeniu (dla dolnego segmentu)."""
    rows = {}
    for r, g in mask:
        rows.setdefault(r, []).append(g)
    solid = None
    for r, gs in rows.items():
        gs.sort()
        runs, start = [], gs[0]
        for a, b in zip(gs, gs[1:] + [None]):
            if b != a + 1:
                runs.append((start, a))
                start = b
        for g0, g1 in runs:
            # rozdziel bieg na odcinki o jednakowym sasiedztwie gora/dol
            seg_start = g0
            for g in range(g0, g1 + 1):
                def key(gg):
                    return ((r - 1, gg) in mask, (r + 1, gg) in mask)
                if g == g1 or key(g + 1) != key(g):
                    up, dn = key(g)
                    top_e = 0 if up else (joint_top if (joint_top is not None and r == HEAD_ROWS) else m)
                    bot_e = 0 if dn else m
                    x0 = gx(seg_start) - (0 if (r, seg_start - 1) in mask else m)
                    x1 = gx(g + 1) + (0 if (r, g + 1) in mask else m)
                    b = rect(x0, x1, ry(r) - bot_e, ry(r) + P + top_e, z0, z1)
                    solid = b if solid is None else solid.union(b)
                    seg_start = g + 1
    # rogi wypukle: dopelnij naroza (piksel bez sasiada w x i y)
    for r, g in mask:
        for dx in (-1, 1):
            for dy in (-1, 1):
                if (r, g + dx) in mask or (r - dy, g) in mask:
                    continue
                if dy == 1 and r == HEAD_ROWS and joint_top is not None:
                    ey = joint_top
                else:
                    ey = m
                if ey <= 0 or m <= 0:
                    continue
                cx0 = gx(g + 1) if dx > 0 else gx(g) - m
                cy0 = ry(r) + P if dy > 0 else ry(r) - ey
                solid = solid.union(rect(cx0, cx0 + m, cy0, cy0 + ey, z0, z1))
    return solid.clean()


class Seg:
    def __init__(self, name, mask, joint_top):
        self.name, self.mask, self.jt = name, mask, joint_top
        self.cols = {}
        for r, g in mask:
            self.cols.setdefault(g, []).append(r)

    def inserts(self, z0, z1):
        return region(self.mask, MARGIN - CLR, z0, z1, 0.0 if self.jt else None)


def boss_list(seg):
    xi = BOSS_W / 2
    if seg.name == "glowa":
        xs = gx(HEAD_G[1] + 1) + MARGIN - xi
        return [(sx * xs, ry(r) + P / 2) for sx in (-1, 1) for r in (1, 6)]
    xb = gx(BODY_G[1] + 1) + MARGIN - xi
    xf = gx(FOOT_G[1][1] + 1) + MARGIN - xi
    return ([(sx * xb, ry(r) + P / 2) for sx in (-1, 1) for r in (9, 15)] +
            [(sx * xf, ry(ROWS - 2) + P / 2) for sx in (-1, 1)])


def frame(seg):
    jt = seg.jt
    f = region(seg.mask, MARGIN + WALL, 0, DEPTH, 0.0 if jt else None)
    f = f.cut(region(seg.mask, MARGIN, LIP, DEPTH + 1, 1.0 if jt else None))
    f = f.cut(region(seg.mask, 0.0, -1, LIP + 1, 1.0 if jt else None))
    zb = Z_LED + LEDPLATE_T + 0.2
    for x, y in boss_list(seg):
        f = f.union(rect(x - BOSS_W / 2, x + BOSS_W / 2, y - BOSS_L / 2, y + BOSS_L / 2, zb, Z_BACK))
        f = f.cut(cq.Workplane("XY").workplane(offset=Z_BACK - INSERT_DEPTH).center(x, y)
                  .circle(INSERT_HOLE / 2).extrude(INSERT_DEPTH))
    xw = gx(BODY_G[1] + 1) + MARGIN + WALL / 2          # srodek scianki tulowia
    if seg.name == "glowa":
        yb = JOINT_Y                                     # spod glowy
        # przepust przewodow do tulowia
        f = f.cut(rect(-6, 6, yb - 1, yb + WALL + 1, Z_LED + LEDPLATE_T + 0.5, Z_BACK - 0.5))
        for sx in (-1, 1):
            for z in (12.0, 30.0):
                f = f.cut(cq.Workplane("XZ").workplane(offset=-yb).center(sx * xw, z)
                          .circle(DOWEL / 2).extrude(-4.0))
    else:
        for sx in (-1, 1):
            for z in (12.0, 30.0):
                f = f.cut(cq.Workplane("XZ").workplane(offset=-JOINT_Y).center(sx * xw, z)
                          .circle(DOWEL / 2).extrude(8.0))
        # kabel zasilania od dolu (miedzy stopami) i przycisk w prawej scianie tulowia
        yb = ry(ROWS - 1) - MARGIN - WALL
        f = f.cut(cq.Workplane("XZ").workplane(offset=-(yb - 1)).center(0, Z_WIRE)
                  .circle(3.2).extrude(-(WALL + 2)))
        xr = gx(BODY_G[1] + 1) + MARGIN
        f = f.cut(cq.Workplane("YZ").workplane(offset=xr - 1).center(ry(12) + P / 2, Z_WIRE)
                  .circle(3.5).extrude(WALL + 2))
    return f


def front(seg):
    """Zwraca (czesc przezroczysta, czarne linie siatki) - jeden obiekt dwukolorowy."""
    plate = seg.inserts(0, FRONT_T)
    lines = None
    hw = LINE_W / 2
    for r, g in seg.mask:
        segs = []
        if (r, g + 1) in seg.mask:      # linia pionowa po prawej
            x = gx(g + 1)
            segs.append(rect(x - hw, x + hw, ry(r) - hw, ry(r) + P + hw, 0, LINE_D))
        if (r + 1, g) in seg.mask:      # linia pozioma pod spodem
            y = ry(r)
            segs.append(rect(gx(g) - hw, gx(g + 1) + hw, y - hw, y + hw, 0, LINE_D))
        for b in segs:
            lines = b if lines is None else lines.union(b)
    lines = lines.intersect(plate).clean()
    return plate.cut(lines).clean(), lines


def grid(seg):
    g = seg.inserts(0, GRID_DEPTH)
    cell = P - PART_T
    pts = [(gx(c) + P / 2, ry(r) + P / 2) for r, c in seg.mask]
    return g.cut(cq.Workplane("XY").pushPoints(pts).rect(cell, cell).extrude(GRID_DEPTH))


def led_plate(seg):
    p = seg.inserts(0, LEDPLATE_T)
    for g, rs in seg.cols.items():
        x = gx(g) + P / 2
        y0, y1 = ry(max(rs)), ry(min(rs)) + P
        p = p.cut(rect(x - STRIP_W / 2, x + STRIP_W / 2, y0 - MARGIN, y1 + MARGIN, -1, STRIP_D))
        for y in (y0 + 3.0, y1 - 3.0):
            p = p.cut(rect(x - 3, x + 3, y - 1.5, y + 1.5, -1, LEDPLATE_T + 1))
    for x, y in boss_list(seg):
        p = p.cut(rect(x - BOSS_W / 2 - 1, x + BOSS_W / 2 + 1, y - BOSS_L / 2 - 0.3, y + BOSS_L / 2 + 0.3,
                       -1, LEDPLATE_T + 1))
    return p


def keyhole(c, x, y):
    c = c.cut(cq.Workplane("XY").center(x, y).circle(4.5).extrude(BACK_T))
    return c.cut(rect(x - 2.25, x + 2.25, y, y + 10, 0, BACK_T))


def back_cover(seg):
    # lokalnie: z = 0 strona wewnetrzna, z = BACK_T strona od sciany
    c = seg.inserts(0, BACK_T)
    for x, y in boss_list(seg):
        c = c.cut(cq.Workplane("XY").center(x, y).circle(1.7).extrude(BACK_T))
        c = c.cut(cq.Workplane("XY").workplane(offset=BACK_T - 1.8).center(x, y).circle(3.1).extrude(1.8))
    rib_h = CAVITY_BACK - 0.2
    if seg.name == "glowa":
        ribs = [(gx(g), JOINT_Y + 12, ry(0) + P - 12) for g in (2, 4, 6, 8)]
        keys = [(gx(3), ry(3)), (gx(7), ry(3))]
        stand = []
    else:
        ribs = [(gx(g), ry(ROWS - 1) + 12, JOINT_Y - 12) for g in (3, 5, 7)]
        keys = [(gx(4), ry(10)), (gx(6), ry(10))]
        stand = [(gx(4) + dx, ry(14) + dy) for dx in (-8.0, 8.0) for dy in (0.0, 14.0)]
    for x, y0, y1 in ribs:
        c = c.union(rect(x - 1.5, x + 1.5, y0, y1, -rib_h, 0))
    for x, y in keys:
        c = keyhole(c, x, y)
    for x, y in stand:   # dystanse M2 pod ESP32-C3 SuperMini (rozstaw 16 x 14)
        c = c.union(cq.Workplane("XY").workplane(offset=-3.0).center(x, y).polygon(6, 5.5).extrude(3.2))
        c = c.cut(cq.Workplane("XY").workplane(offset=-3.0).center(x, y).circle(0.9).extrude(3.0))
    return c


# ---------------- MAPA LED (WLED, macierz 10 x 20, -1 = brak piksela) ----------------
def ledmap(segs):
    phys = []
    for seg in segs[::-1]:           # sterownik w tulowiu: najpierw tulow ze stopami, potem glowa
        for i, g in enumerate(sorted(seg.cols)):
            rs = sorted(seg.cols[g], reverse=True)     # od dolu do gory
            if i % 2:
                rs.reverse()
            phys += [(r, g) for r in rs]
    m = [-1] * (NG * ROWS)
    for idx, (r, g) in enumerate(phys):
        m[r * NG + g] = idx
    return {"n": "Cripolampa 10x20", "width": NG, "height": ROWS, "map": m}, len(phys)


def main():
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
    os.makedirs(out, exist_ok=True)
    segs = [Seg("glowa", HEAD, False), Seg("tulow_stopy", LOWER, True)]
    asm = cq.Assembly(name="cripolampa_postac")
    colors = {"rama": cq.Color(0.05, 0.05, 0.05), "front": cq.Color(0.9, 0.95, 0.9, 0.45),
              "przegrody": cq.Color(0.95, 0.95, 0.95), "plyta": cq.Color(0.9, 0.9, 0.9),
              "pokrywa": cq.Color(0.3, 0.3, 0.3)}
    placed = {}
    for s in segs:
        clear, lines = front(s)
        parts = {"rama_czarna": (frame(s), 0), "front_PETG_natural": (clear, Z_FRONT),
                 "front_czarne_linie": (lines, Z_FRONT),
                 "plyta_LED": (led_plate(s), Z_LED), "pokrywa_tylna": (back_cover(s), Z_BACK)}
        if GRID:
            parts["przegrody_biale"] = (grid(s), Z_GRID)
        for pn, (wp, z) in parts.items():
            name = f"{s.name}_{pn}"
            cq.exporters.export(wp, os.path.join(out, f"{name}.stl"), tolerance=0.05, angularTolerance=0.2)
            cq.exporters.export(wp, os.path.join(out, f"{name}.step"))
            asm.add(wp.translate((0, 0, z)).rotate((0, 0, 0), (1, 0, 0), 90), name=name,
                    color=(colors["rama"] if "linie" in pn else colors[pn.split("_")[0]]))
            placed[name] = z
    asm.save(os.path.join(out, "cripolampa_postac_zlozenie.step"))
    lm, n = ledmap(segs)
    with open(os.path.join(out, "ledmap.json"), "w") as fh:
        json.dump(lm, fh)
    with open(os.path.join(out, "_placement.json"), "w") as fh:
        json.dump({"z": placed, "head": sorted(HEAD), "lower": sorted(LOWER)}, fh)
    w = NG * P + 2 * (MARGIN + WALL)
    h = ROWS * P + 3 * (MARGIN + WALL)
    print(f"Lampa {w:.1f} x {h:.1f} x {DEPTH:.0f} mm, LED {n}")


if __name__ == "__main__":
    main()
