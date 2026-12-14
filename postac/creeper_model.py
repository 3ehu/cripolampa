"""
Cripolampa - creeper "cala postac", model 3D gotowy do druku (standard jak jednorozec A80).

Sylwetka: siatka 10 x 20 pikseli po 16,7 mm (tasma WS2812B 60 LED/m), 148 diod:
  glowa 8 x 8, tulow 6 x 12, stopy 3 x 3 wystajace na boki. Lampa 187 x 363 x 40 mm, na sciane.

Budowa (od frontu):
  rama            PETG zielony       kontur 10 mm, kolnierz 2 mm
  front           PETG naturalny 1,6 mm + czarna siatka pikseli 0,8 mm z PETG czarnego (dwukolor)
  przegrody       PETG bialy, 24 mm (odleglosc LED - dyfuzor)
  plyta LED       PETG bialy, kanaly 10,6 mm pod tasme 10 mm IP30
  pokrywa tylna   PETG zielony, zebra dociskaja plyte LED, kieszenie na elektronike
Elektronika w tulowiu: ESP32-S3 SuperMini + plytka z 74AHCT125N (DIP-14), opcjonalnie
TTP223 w kieszeni w prawej scianie tulowia (dotyk przez 1,4 mm scianki) i mikrofon INMP441
w kieszeni w lewej scianie tulowia (otwor akustyczny 1,5 mm w bok).

Lampa nie miesci sie w calosci na stole 256 mm (363 mm wysokosci), wiec kazda czesc jest
w dwoch segmentach: GLOWA (153 x 153 mm) i TULOW ze stopami (187 x 210 mm). Podzial idzie
po czarnej scianie miedzy glowa a tulowiem, wiec zaden piksel nie jest przeciety.
Glowa stoi na sciankach tulowia na 4 kolkach 3 mm (klej CA / epoksyd).

Uruchomienie: python3 creeper_model.py      (CadQuery 2.x, shapely)
Wynik: model_creeper/  STEP (zlozenie + czesci), STL do druku (w orientacji do druku).
"""
import os
import json
import cadquery as cq
from shapely.geometry import box, LineString, Polygon
from shapely.ops import unary_union

# ---------------- SYLWETKA ----------------
P = 1000 / 60
NG, ROWS = 10, 20        # kolumny 0..9, wiersze 0..19 (od gory)
HEAD_ROWS = 8
HEAD_G = (1, 8)
BODY_G = (2, 7)
FOOT_ROWS = 3
FOOT_G = ((0, 2), (7, 9))

HEAD = {(r, g) for r in range(HEAD_ROWS) for g in range(HEAD_G[0], HEAD_G[1] + 1)}
LOWER = {(r, g) for r in range(HEAD_ROWS, ROWS) for g in range(BODY_G[0], BODY_G[1] + 1)}
for _g0, _g1 in FOOT_G:
    LOWER |= {(r, g) for r in range(ROWS - FOOT_ROWS, ROWS) for g in range(_g0, _g1 + 1)}
CELLS = HEAD | LOWER

# ---------------- PARAMETRY (jak w A80) ----------------
DEPTH = 40.0
LIP = 2.0
MARGIN = 5.0
WALL = 5.0               # kontur = MARGIN + WALL = 10 mm
FRONT_T = 1.6
LINE_W, LINE_D = 0.8, 0.4
PART_T = 1.2
LEDPLATE_T = 2.4
BACK_T = 3.0
CAVITY_BACK = 7.0
CLR = 0.1
STRIP_W, STRIP_D = 10.6, 0.6
FIT_CLR = 0.3            # dodatkowy luz frontu, przegrod i plyty LED na obwodzie (razem z CLR 0,4 mm na strone)
MARK_W, MARK_D = 1.0, 1.0      # rowek-znacznik srodkowej linii ciecia (szer., gleb. od strony tasmy)
HOLE_W, HOLE_IN, HOLE_OUT = 7.0, 2.5, 6.0   # naciecie na przewody: szer., pod tasma od linii ciecia, na zewnatrz
BOSS_W, BOSS_L = 7.0, 12.0
INSERT_HOLE, INSERT_DEPTH = 4.2, 6.0
DOWEL = 3.1
DOWEL_HEAD, DOWEL_BODY = 4.0, 8.0     # glebokosc otworow kolkow 3 x 12 (glowa / tulow)

Z_FRONT = LIP
Z_GRID = Z_FRONT + FRONT_T
Z_BACK = DEPTH - BACK_T
Z_LED = Z_BACK - CAVITY_BACK - LEDPLATE_T
GRID_DEPTH = Z_LED - Z_GRID
Z_WIRE = Z_LED + LEDPLATE_T + CAVITY_BACK / 2
Z_BOSS = Z_LED + LEDPLATE_T + 0.2

MIT = dict(join_style="mitre", mitre_limit=2.0)
BIG = 1000
JOINT_Y = (ROWS - HEAD_ROWS) * P       # gora tulowia = spod scianki glowy


def gx(g):               # lewa krawedz kolumny g (mm), widok od frontu
    return (g - NG / 2) * P


def ry(r):               # dolna krawedz wiersza r; glowa uniesiona o kontur nad tulowiem
    return (ROWS - 1 - r) * P + (MARGIN + WALL if r < HEAD_ROWS else 0.0)


def cell(r, g, inset=0.0):
    return box(gx(g) + inset, ry(r) + inset, gx(g) + P - inset, ry(r) + P - inset)


def rect(x0, x1, y0, y1, z0, z1):
    return (cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0)
            .translate(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)))


def _wire(coords):
    pts = [cq.Vector(x, y, 0) for x, y in list(coords)[:-1]]
    return cq.Wire.makePolygon(pts, close=True)


def ext(geom, z0, z1):
    """Wyciagniecie geometrii shapely (Polygon/MultiPolygon) od z0 do z1."""
    geom = geom.buffer(0)
    polys = [geom] if isinstance(geom, Polygon) else list(getattr(geom, "geoms", []))
    solids = []
    for p in polys:
        if p.is_empty or p.area < 1e-3:
            continue
        p = p.simplify(0.001)
        face = cq.Face.makeFromWires(_wire(p.exterior.coords), [_wire(i.coords) for i in p.interiors])
        solids.append(cq.Solid.extrudeLinear(face, cq.Vector(0, 0, z1 - z0)).translate(cq.Vector(0, 0, z0)))
    wp = cq.Workplane("XY").add(solids[0])
    for s in solids[1:]:
        wp = wp.union(cq.Workplane("XY").add(s))
    return wp


# ---------------- SEGMENTY ----------------
class Seg:
    def __init__(self, name, cells, clip_top):
        self.name, self.cells = name, cells
        c2d = unary_union([cell(r, g) for r, g in cells])
        outline = Polygon(c2d.buffer(MARGIN + WALL, **MIT).exterior)
        cavity = c2d.buffer(MARGIN, **MIT)
        if clip_top:      # tulow: od gory zamyka go dolna scianka glowy
            clip = box(-BIG, -BIG, BIG, JOINT_Y)
            outline, cavity = outline.intersection(clip), cavity.intersection(clip)
        self.c2d, self.outline, self.cavity = c2d, outline, cavity
        self.inner = cavity.buffer(-CLR, **MIT)
        self.runs = []
        for g in range(NG):
            cur = []
            for r in range(ROWS):
                if (r, g) in cells:
                    cur.append(r)
                elif cur:
                    self.runs.append((g, cur))
                    cur = []
            if cur:
                self.runs.append((g, cur))


SEG_HEAD = Seg("glowa", HEAD, False)
SEG_BODY = Seg("tulow", LOWER, True)
SEGS = [SEG_HEAD, SEG_BODY]

# Slupki pod wkrety pokrywy: (wiersz, kolumna, strona), przy bocznej krawedzi piksela.
# Slupek stoi w pasie kolnierza (poza pikselem) i wchodzi w scianke ramy na calej glebokosci;
# front, przegrody i plyta LED maja w tym miejscu wyciecia, wiec wsuwaja sie od tylu bez
# zaczepiania. Wtopka na granicy wnetrze / scianka, pokrywa ma jezyczek we wglebieniu scianki.
BOSS_IN, BOSS_OUT = 1.1, 9.0            # zasieg slupka od krawedzi piksela (mm)
NOTCH_CLR = 0.2
BOSS_CELLS = {"glowa": [(1, 1, -1), (6, 1, -1), (1, 8, 1), (6, 8, 1)],
              "tulow": [(9, 2, -1), (9, 7, 1), (15, 2, -1), (15, 7, 1), (18, 0, -1), (18, 9, 1)]}


def bosses(seg):
    out = []
    for r, g, s in BOSS_CELLS[seg.name]:
        edge = gx(g) if s < 0 else gx(g + 1)
        out.append((edge + s * MARGIN, ry(r) + P / 2, s, edge))
    return out


def boss_feet(seg):
    out = []
    for x, y, s, edge in bosses(seg):
        xa, xb = sorted((edge + s * BOSS_IN, edge + s * BOSS_OUT))
        out.append(box(xa, y - BOSS_L / 2, xb, y + BOSS_L / 2).intersection(seg.outline))
    return out


# Elektronika na pokrywie tulowia (kieszenie, klej na goraco / tasma 2-str.)
PERF = (-24.0, 120.0, 41.0, 31.0)      # plytka uniwersalna 40 x 30 z 74AHCT125N (x, y, szer, wys)
ESP = (25.0, 120.0, 23.5, 19.0)        # ESP32-S3 SuperMini 22,5 x 18
CABLE_X = 0.0                          # kabel zasilania od dolu, miedzy stopami, otwor 6,4 mm
# Czujnik dotyku TTP223 (opcja): kieszen w prawej scianie tulowia, na wysokosci wiersza 12
TTP_Y = ry(12) + P / 2
TTP_X = gx(BODY_G[1] + 1) + MARGIN     # wewnetrzna powierzchnia scianki
TTP_POCKET = (16.0, 11.5, 3.6)         # dl. (y) x wys. (z) x glebokosc w scianke
TTP_Z = (25.0, 36.5)
# Mikrofon I2S INMP441 (opcja, efekty audio WLED): kieszen od srodka w lewej sciance tulowia,
# na wysokosci TTP223 (lustrzanie), otwor akustyczny w bok. Modul wklejony otworem w PCB do
# scianki, z pierscieniem z pianki 0,8 mm jako uszczelka; MEMS i elementy chowaja sie w kieszeni.
MIC_Y = TTP_Y
MIC_X = -TTP_X                          # wewnetrzna powierzchnia lewej scianki
MIC_POCKET = (14.5, 14.5, 3.6)         # dl. (y) x wys. (z) x glebokosc w scianke
MIC_Z = (22.4, 36.9)
MIC_HOLE, MIC_CBORE = 1.5, (3.0, 0.6)  # otwor akustyczny + poglebienie od zewnatrz (srednica, glebokosc)
# Dziurki od klucza (po 2 w kazdej pokrywie, na jednej wysokosci)
KEYS = {"glowa": [(gx(2) + P / 2, ry(2) + P / 2), (gx(7) + P / 2, ry(2) + P / 2)],
        "tulow": [(gx(3) + P / 2, ry(10) + P / 2), (gx(6) + P / 2, ry(10) + P / 2)]}
# Kolki glowa/tulow: srodek bocznych scianek tulowia, na dwoch wysokosciach
DOWEL_X = gx(BODY_G[1] + 1) + MARGIN + WALL / 2
DOWELS = [(sx * DOWEL_X, z) for sx in (-1, 1) for z in (12.0, 30.0)]
WIRE_PASS = (-6.0, 6.0, Z_LED + LEDPLATE_T + 0.5, Z_BACK - 0.5)   # przepust przewodow glowa <-> tulow


def boss_notch(seg):
    """Wyciecia (2D) pod slupki w czesciach wkladanych od tylu: front, przegrody, plyta LED."""
    return unary_union([f.buffer(NOTCH_CLR, **MIT) for f in boss_feet(seg)])


# ---------------- CZESCI ----------------
def frame(seg):
    lip = seg.outline.difference(seg.c2d)
    walls = seg.outline.difference(seg.cavity)
    f = ext(lip, 0, LIP).union(ext(walls, 0, DEPTH))
    for (x, y, s, edge), b in zip(bosses(seg), boss_feet(seg)):
        f = f.union(ext(b, LIP - 0.01, Z_BACK))
        f = f.cut(ext(b, Z_BACK, DEPTH + 1))          # wglebienie na jezyczek pokrywy
        f = f.cut(cq.Workplane("XY").workplane(offset=Z_BACK - INSERT_DEPTH).center(x, y)
                  .circle(INSERT_HOLE / 2).extrude(INSERT_DEPTH + 0.01))
    if seg.name == "glowa":
        # spod glowy: przepust przewodow i otwory kolkow (w gore)
        x0, x1, z0, z1 = WIRE_PASS
        f = f.cut(rect(x0, x1, JOINT_Y - 1, JOINT_Y + WALL + 1, z0, z1))
        for x, z in DOWELS:
            f = f.cut(cq.Workplane("XZ", origin=(0, JOINT_Y, 0)).center(x, z).circle(DOWEL / 2)
                      .extrude(-DOWEL_HEAD))
    else:
        for x, z in DOWELS:
            f = f.cut(cq.Workplane("XZ", origin=(0, JOINT_Y, 0)).center(x, z).circle(DOWEL / 2)
                      .extrude(DOWEL_BODY))
        # kabel zasilania od dolu (miedzy stopami)
        yb = ry(ROWS - 1) - MARGIN - WALL
        f = f.cut(cq.Workplane("XZ", origin=(0, yb - 1, 0)).center(CABLE_X, Z_WIRE)
                  .circle(3.2).extrude(-(WALL + 2)))
        # TTP223: kieszen od srodka w prawej sciance tulowia + znacznik na zewnatrz
        L, H, D = TTP_POCKET
        f = f.cut(rect(TTP_X - 1, TTP_X + D, TTP_Y - L / 2, TTP_Y + L / 2, TTP_Z[0], TTP_Z[1]))
        xo = TTP_X + WALL
        zc = (TTP_Z[0] + TTP_Z[1]) / 2
        ring = (cq.Workplane("YZ", origin=(xo - 0.4, 0, 0)).center(TTP_Y, zc).circle(5.0).circle(3.5)
                .extrude(1.0))
        f = f.cut(ring)
        # INMP441: kieszen od srodka w lewej sciance tulowia + otwor akustyczny w bok
        L, H, D = MIC_POCKET
        f = f.cut(rect(MIC_X - D, MIC_X + 1, MIC_Y - L / 2, MIC_Y + L / 2, MIC_Z[0], MIC_Z[1]))
        zc = (MIC_Z[0] + MIC_Z[1]) / 2
        xo = MIC_X - WALL
        f = f.cut(cq.Workplane("YZ", origin=(xo - 0.5, 0, 0)).center(MIC_Y, zc)
                  .circle(MIC_HOLE / 2).extrude(WALL - D + 0.6))
        f = f.cut(cq.Workplane("YZ", origin=(xo - 0.01, 0, 0)).center(MIC_Y, zc)
                  .circle(MIC_CBORE[0] / 2).extrude(MIC_CBORE[1] + 0.01))
    return f.clean()


def fit_area(inner, notches):
    """Obrys czesci wkladanych od tylu (front, przegrody, plyta LED) z luzem FIT_CLR."""
    return inner.buffer(-FIT_CLR, **MIT).difference(notches.buffer(FIT_CLR, **MIT))


def front(seg):
    """(czesc przezroczysta, czarne linie) - jeden obiekt dwukolorowy, licem do stolu."""
    hw = LINE_W / 2
    lines = []
    for r, g in seg.cells:
        if (r, g + 1) in seg.cells:
            x = gx(g + 1)
            lines.append(box(x - hw, ry(r) - hw, x + hw, ry(r) + P + hw))
        if (r + 1, g) in seg.cells:
            y = ry(r)
            lines.append(box(gx(g) - hw, y - hw, gx(g + 1) + hw, y + hw))
    plate = fit_area(seg.inner, boss_notch(seg))
    ln = unary_union(lines).intersection(plate)
    clear = ext(plate, 0, FRONT_T).cut(ext(ln, 0, LINE_D))
    return clear.clean(), ext(ln, 0, LINE_D)


def grid(seg):
    holes = unary_union([cell(r, g, PART_T / 2) for r, g in seg.cells])
    return ext(fit_area(seg.inner, boss_notch(seg)).difference(holes), 0, GRID_DEPTH).clean()


def led_plate(seg):
    shape = fit_area(seg.inner, boss_notch(seg))
    for g, rs in seg.runs:
        x = gx(g) + P / 2
        y0, y1 = ry(max(rs)), ry(min(rs)) + P
        # naciecia na przewody: od linii ciecia tasmy (pady) na zewnatrz, otwarte do krawedzi plyty
        shape = shape.difference(box(x - HOLE_W / 2, y0 - HOLE_OUT, x + HOLE_W / 2, y0 + HOLE_IN))
        shape = shape.difference(box(x - HOLE_W / 2, y1 - HOLE_IN, x + HOLE_W / 2, y1 + HOLE_OUT))
    p = ext(shape, 0, LEDPLATE_T)
    for g, rs in seg.runs:
        x = gx(g) + P / 2
        y0, y1 = ry(max(rs)), ry(min(rs)) + P
        p = p.cut(rect(x - STRIP_W / 2, x + STRIP_W / 2, y0 - MARGIN, y1 + MARGIN, -1, STRIP_D))
    # znacznik pozycjonowania: rowek w poprzek calej plyty na srodkowej linii ciecia tasmy
    rows = sorted({r for r, g in seg.cells})
    ym = ry((rows[0] + rows[-1] + 1) // 2 - 1)
    p = p.cut(rect(-BIG, BIG, ym - MARK_W / 2, ym + MARK_W / 2, -1, MARK_D))
    return p.clean()


def ribs(seg):
    """Przerywane zebra dociskowe (przerwy na przewody miedzy kolumnami)."""
    avoid = [box(x - 9, y - 9, x + 9, y + 9) for x, y, _, _ in bosses(seg)]
    avoid += [box(x - 7, y - 7, x + 7, y + 16) for x, y in KEYS[seg.name]]
    avoid += [box(gx(g) + P / 2 - 6, y - 6, gx(g) + P / 2 + 6, y + 6)
              for g, rs in seg.runs for y in (ry(max(rs)), ry(min(rs)) + P)]
    if seg.name == "glowa":
        avoid += [box(-14, JOINT_Y - 1, 14, JOINT_Y + 22)]                 # przepust przewodow
    else:
        avoid += [box(PERF[0] - PERF[2] / 2 - 5, PERF[1] - PERF[3] / 2 - 5,
                      ESP[0] + ESP[2] / 2 + 5, PERF[1] + PERF[3] / 2 + 5)]  # elektronika
        avoid += [box(CABLE_X - 12, -6, CABLE_X + 12, 22)]
        avoid += [box(TTP_X - 14, TTP_Y - 12, TTP_X + 6, TTP_Y + 12)]
        avoid += [box(MIC_X - 6, MIC_Y - 12, MIC_X + 14, MIC_Y + 12)]
        avoid += [box(-14, JOINT_Y - 22, 14, JOINT_Y + 1)]
    area = seg.inner.buffer(-6, **MIT).difference(unary_union(avoid))
    out = []
    for g in range(1, NG, 2):
        x = gx(g)
        ln = area.intersection(LineString([(x, -50), (x, 400)]))
        for part in getattr(ln, "geoms", [ln]):
            if part.is_empty or part.length < 8:
                continue
            _, ya, _, yb = part.bounds
            y = ya
            while y < yb - 8:
                out.append((x, y, min(y + 18, yb)))
                y += 30
    return out


def back_cover(seg):
    """Lokalnie: z = 0 strona wewnetrzna, z = BACK_T strona od sciany."""
    tabs = [f.buffer(-0.15, **MIT) for f in boss_feet(seg)]
    c = ext(unary_union([seg.inner] + tabs), 0, BACK_T)
    rib_h = CAVITY_BACK - 0.2
    for x, y0, y1 in ribs(seg):
        c = c.union(rect(x - 1.5, x + 1.5, y0, y1, -rib_h, 0))
    for x, y, _, _ in bosses(seg):
        c = c.cut(cq.Workplane("XY").center(x, y).circle(1.7).extrude(BACK_T))
        c = c.cut(cq.Solid.makeCone(1.7, 3.3, 1.6, pnt=cq.Vector(x, y, BACK_T - 1.6)))   # M3 DIN 7991
    for x, y in KEYS[seg.name]:
        c = c.cut(cq.Workplane("XY").center(x, y).circle(4.5).extrude(BACK_T))
        c = c.cut(rect(x - 2.25, x + 2.25, y, y + 10, 0, BACK_T))
    if seg.name == "tulow":
        for (x, y, w, h), d in ((PERF, 2.0), (ESP, 1.2)):
            c = c.cut(rect(x - w / 2, x + w / 2, y - h / 2, y + h / 2, 0, d))
            for sx in (-1, 1):                    # rogi-zaczepy ustalaja plytke
                for sy in (-1, 1):
                    cx, cy = x + sx * (w / 2 + 1), y + sy * (h / 2 + 1)
                    c = c.union(rect(cx - 1, cx + 1, cy - 1, cy + 1, -2.0, 0))
        for sx in (-1, 1):                        # slupki pod opaske (odciazenie kabla)
            c = c.union(rect(CABLE_X + sx * 6 - 1.5, CABLE_X + sx * 6 + 1.5, 10, 13, -5.0, 0))
    return c.clean()


# ---------------- MAPA LED (9.12.2026: start w prawej stopie, patrzac na front) ----------------
# Tasma: prawa stopa (dol) -> pionowa serpentyna kolumnami w lewo przez stopy i tulow -> ostatnia
# kolumna lewej stopy -> przepust -> prawa kolumna glowy (dol) -> serpentyna w lewo przez glowe.
def ledmap():
    phys = []
    for seg in (SEG_BODY, SEG_HEAD):             # sterownik w tulowiu: najpierw tulow, potem glowa
        cols = {}
        for r, g in seg.cells:
            cols.setdefault(g, []).append(r)
        for i, g in enumerate(sorted(cols, reverse=True)):   # od prawej kolumny (patrzac na front)
            rs = sorted(cols[g], reverse=True)   # od dolu do gory
            if i % 2:
                rs.reverse()
            phys += [(r, g) for r in rs]
    m = [-1] * (NG * ROWS)
    for idx, (r, g) in enumerate(phys):
        m[r * NG + g] = idx
    return {"n": "Cripolampa 10x20", "width": NG, "height": ROWS, "map": m}


COLORS = {"rama": (0.30, 0.66, 0.24), "pokrywa": (0.30, 0.66, 0.24),
          "front": (0.92, 0.94, 0.90), "linie": (0.05, 0.05, 0.05),
          "przegrody": (0.97, 0.97, 0.97), "plyta": (0.90, 0.90, 0.90)}
MATERIAL = {"rama": "PETG_zielony", "front": "PETG_natural", "linie": "PETG_czarny",
            "przegrody": "PETG_biale", "plyta": "PETG_biala", "pokrywa": "PETG_zielony"}


def build():
    parts = {}
    for seg in SEGS:
        clear, lines = front(seg)
        s = seg.name
        parts[f"{s}_rama_PETG_zielony"] = ("rama", frame(seg), 0.0)
        parts[f"{s}_front_PETG_natural"] = ("front", clear, Z_FRONT)
        parts[f"{s}_front_linie_PETG_czarny"] = ("linie", lines, Z_FRONT)
        parts[f"{s}_przegrody_PETG_biale"] = ("przegrody", grid(seg), Z_GRID)
        parts[f"{s}_plyta_LED_PETG_biala"] = ("plyta", led_plate(seg), Z_LED)
        parts[f"{s}_pokrywa_PETG_zielony"] = ("pokrywa", back_cover(seg), Z_BACK)
    # Model liczony jest w ukladzie "jak na rysunku", a front w z = 0 patrzy w -z, wiec odbijamy go
    # w osi x: patrzac na front lampy, TTP223 jest w prawej sciance (jak w A80).
    return {n: (k, wp.mirror("YZ"), z) for n, (k, wp, z) in parts.items()}


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    out = os.path.join(here, "model_creeper")
    os.makedirs(out, exist_ok=True)
    parts = build()
    asm = cq.Assembly(name="creeper")
    info = {}
    for name, (kind, wp, z) in parts.items():
        cq.exporters.export(wp, os.path.join(out, f"{name}.step"))
        pr = wp
        if kind == "pokrywa":                    # do druku: strona od sciany na stole
            pr = wp.rotate((0, 0, 0), (1, 0, 0), 180)
        bb = pr.val().BoundingBox()
        pr = pr.translate((0, 0, -bb.zmin))
        cq.exporters.export(pr, os.path.join(out, f"{name}.stl"), tolerance=0.05, angularTolerance=0.2)
        asm.add(wp.translate((0, 0, z)).rotate((0, 0, 0), (1, 0, 0), 90), name=name,
                color=cq.Color(*COLORS[kind]))
        bb = wp.val().BoundingBox()
        info[name] = {"z": z, "kind": kind, "wymiary_mm": [round(bb.xlen, 1), round(bb.ylen, 1), round(bb.zlen, 1)],
                      "objetosc_cm3": round(wp.val().Volume() / 1000, 1)}
        print(f"{name:40s} {bb.xlen:6.1f} x {bb.ylen:6.1f} x {bb.zlen:5.1f}  {wp.val().Volume()/1000:6.1f} cm3")
    asm.save(os.path.join(out, "creeper_zlozenie.step"))
    lm = ledmap()
    with open(os.path.join(out, "ledmap.json"), "w") as fh:
        json.dump(lm, fh)
    mir = lambda p: [-p[0], p[1]]
    with open(os.path.join(out, "_czesci.json"), "w") as fh:
        json.dump({"czesci": info,
                   "kolki_xz": [mir(d) for d in DOWELS], "kolki_y": JOINT_Y,
                   "slupki": {s.name: [mir(b) for b in bosses(s)] for s in SEGS}}, fh, indent=1)
    w = SEG_BODY.outline.bounds
    print(f"Lampa {w[2]-w[0]:.0f} x {SEG_HEAD.outline.bounds[3]-w[1]:.0f} x {DEPTH:.0f} mm, LED {len(CELLS)}, "
          f"odcinkow {len(SEG_HEAD.runs) + len(SEG_BODY.runs)}")


if __name__ == "__main__":
    main()
