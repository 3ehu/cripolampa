"""
Cripolampa - unicorn A80 (about 20% smaller version), 3D model for printing.

Silhouette: 16 x 15 pixel grid at 16.7 mm (WS2812B strip 60 LED/m), 126 LEDs,
19 vertical strip pieces (as in data.json). Lamp 287 x 270 x 40 mm, wall mounted.

Construction (from the front):
  frame           PETG Sakura Pink   10 mm outline, 2 mm flange, covers unlit fields
  front           natural PETG 1.6 mm + black 0.8 mm pixel grid in PETG-CF (two-colour)
  dividers        white PETG, 24 mm (LED to diffuser distance)
  LED plate       white PETG, 10.6 mm channels for 10 mm IP30 strip
  back cover      PETG Sakura Pink, ribs press the LED plate, pockets for electronics
Electronics in the body: ESP32-S3 SuperMini + board with 74AHCT125N (DIP-14), optional
TTP223 in a pocket in the right body wall (touch through 1.4 mm of wall) and an INMP441 microphone
in a pocket in the bottom of the middle leg (1.5 mm sound hole downward).

The lamp does not fit on a 256 mm bed in one piece, so every part is split into
TOP (head with neck) and BOTTOM (body, legs, tail). The split line follows the pixel boundary
(between rows 7 and 8), so it does not change LED spacing: the strip crosses
the split without a break. The frames are glued on 6 pins of 3 mm.

Run: python3 unicorn_A80_model.py      (CadQuery 2.x, shapely)
Output: model_A80/  STEP (assembly + parts), STL for printing (in print orientation).
"""
import os
import json
import cadquery as cq
from shapely.geometry import box, LineString, Polygon, MultiPolygon
from shapely.ops import unary_union
from shapely.affinity import translate

# ---------------- SILHOUETTE (from unicorn.py, ART_A80) ----------------
ART = [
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
NC, NR = 16, 15
CELLS = {(r, c) for r, row in enumerate(ART) for c, ch in enumerate(row) if ch != "."}

# ---------------- PARAMETERS (as in the figure model) ----------------
P = 1000 / 60
DEPTH = 40.0
LIP = 2.0                # frame flange in front of the front panel
MARGIN = 5.0             # flange overlaps the front
WALL = 5.0               # outline = MARGIN + WALL = 10 mm
FRONT_T = 1.6
LINE_W, LINE_D = 0.8, 0.4
PART_T = 1.2
LEDPLATE_T = 2.4
BACK_T = 3.0
CAVITY_BACK = 7.0
CLR = 0.1
STRIP_W, STRIP_D = 10.6, 0.6
FIT_CLR = 0.3            # extra clearance of front, dividers and LED plate around the edge (with CLR 0.4 mm per side)
MARK_W, MARK_D = 1.0, 1.0      # marker groove for the middle cut line (width, depth from the strip side)
HOLE_W, HOLE_IN, HOLE_OUT = 7.0, 2.5, 6.0   # wire notch: width, below the strip from the cut line, outward
BOSS_W, BOSS_L = 7.0, 12.0
INSERT_HOLE, INSERT_DEPTH = 4.2, 6.0      # M3 insert 4-5 mm + room for the screw tip
DOWEL, DOWEL_DEPTH = 3.1, 7.0

Z_FRONT = LIP
Z_GRID = Z_FRONT + FRONT_T
Z_BACK = DEPTH - BACK_T
Z_LED = Z_BACK - CAVITY_BACK - LEDPLATE_T
GRID_DEPTH = Z_LED - Z_GRID
Z_WIRE = Z_LED + LEDPLATE_T + CAVITY_BACK / 2

MIT = dict(join_style="mitre", mitre_limit=2.0)


def gx(c):               # left edge of column c (mm)
    return (c - NC / 2) * P


def ry(r):               # bottom edge of row r (mm), row 0 at the top
    return (NR - 1 - r) * P


def cell(r, c, inset=0.0):
    return box(gx(c) + inset, ry(r) + inset, gx(c) + P - inset, ry(r) + P - inset)


CELLS_2D = unary_union([cell(r, c) for r, c in CELLS])
OUTLINE = Polygon(CELLS_2D.buffer(MARGIN + WALL, **MIT).exterior)   # outer frame outline
CAVITY = CELLS_2D.buffer(MARGIN, **MIT)                              # frame interior
INNER = CAVITY.buffer(-CLR, **MIT)                                   # front, dividers, plate, cover

# ---------------- TOP / BOTTOM SPLIT ----------------
YS = ry(7)               # boundary between rows 7 and 8
XL = gx(5) - MARGIN      # left step (neck / tail)
XR = gx(12) + MARGIN     # right step (under the head)
BIG = 1000


def upper_zone(d=0.0):
    """Area of the TOP part. d moves the middle split segment up so that the whole black
    line (front) or the whole divider (grid) stays in the BOTTOM part."""
    return unary_union([box(-BIG, YS + 2 * MARGIN, BIG, BIG),
                        box(XL, YS + d, BIG, BIG),
                        box(XR, YS - 2 * MARGIN, BIG, BIG)])


def split(shape2d, d=0.0):
    up = upper_zone(d)
    clean = lambda g: g.buffer(-0.002, **MIT).buffer(0.002, **MIT)    # no zero-width slivers on the split
    return {"gora": clean(shape2d.intersection(up)), "dol": clean(shape2d.difference(up))}


def half_of(x, y):
    return "gora" if upper_zone().contains(box(x - .01, y - .01, x + .01, y + .01)) else "dol"


# ---------------- 2D -> 3D ----------------
def _wire(coords):
    pts = [cq.Vector(x, y, 0) for x, y in list(coords)[:-1]]
    return cq.Wire.makePolygon(pts, close=True)


def ext(geom, z0, z1):
    """Extrude shapely geometry (Polygon/MultiPolygon) from z0 to z1."""
    geom = geom.buffer(0)
    polys = [geom] if isinstance(geom, Polygon) else list(getattr(geom, "geoms", []))
    solids = []
    for p in polys:
        if p.is_empty or p.area < 1e-3:
            continue
        p = p.simplify(0.001)
        face = cq.Face.makeFromWires(_wire(p.exterior.coords), [_wire(i.coords) for i in p.interiors])
        solids.append(cq.Solid.extrudeLinear(face, cq.Vector(0, 0, z1 - z0)).translate(cq.Vector(0, 0, z0)))
    if not solids:
        return None
    wp = cq.Workplane("XY").add(solids[0])
    for s in solids[1:]:
        wp = wp.union(cq.Workplane("XY").add(s))
    return wp


def rect(x0, x1, y0, y1, z0, z1):
    return (cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0)
            .translate(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)))


# ---------------- FIXED ELEMENTS ----------------
# Bosses for the cover screws: (row, column, side) - at the side edge of a pixel.
# The boss stands in the flange band (outside the pixel) and merges into the frame wall; it runs through
# the full depth, and the front, dividers and LED plate have cut-outs there, so they
# slide in from the back without catching. The insert sits on the interior / wall boundary,
# the cover has a tab there that goes into a recess in the wall.
BOSS_IN, BOSS_OUT = 1.1, 9.0            # boss reach from the pixel edge (mm)
NOTCH_CLR = 0.2                          # clearance of cut-outs in inserted parts
BOSS_CELLS = [(6, 5, -1), (3, 7, -1), (1, 13, 1), (5, 15, 1), (7, 14, 1),          # top
              (8, 1, -1), (8, 4, -1), (10, 0, -1), (13, 0, -1), (14, 5, 1),
              (9, 11, 1), (13, 12, 1)]                                            # bottom


def bosses():
    pts, feet = [], []
    for r, c, s in BOSS_CELLS:
        edge = gx(c) if s < 0 else gx(c + 1)
        y = ry(r) + P / 2
        pts.append((edge + s * MARGIN, y))                    # insert / screw centre
        xa, xb = sorted((edge + s * BOSS_IN, edge + s * BOSS_OUT))
        feet.append(box(xa, y - BOSS_L / 2, xb, y + BOSS_L / 2).intersection(OUTLINE))
    return pts, feet


BOSSES, BOSS_FEET = bosses()
NOTCHES = unary_union([f.buffer(NOTCH_CLR, **MIT) for f in BOSS_FEET])

# Electronics on the body cover (pockets, hot glue / double-sided tape)
PERF = (-35.0, 66.0, 41.0, 31.0)        # 40 x 30 perfboard with 74AHCT125N (x, y, width, height)
ESP = (12.0, 64.0, 23.5, 19.0)          # ESP32-S3 SuperMini 22.5 x 18
# Power cable entry: bottom of the front leg (columns 9-10), 6.4 mm hole
CABLE_X = gx(10)
# TTP223 touch sensor (optional): pocket in the right body wall, at the height of row 11
TTP_Y = ry(11) + P / 2
TTP_X = gx(13) + MARGIN                # inner wall surface
TTP_POCKET = (16.0, 11.5, 3.6)         # length (y) x height (z) x depth into the wall
TTP_Z = (25.0, 36.5)
# INMP441 I2S microphone (optional, WLED audio effects): pocket from the inside in the bottom of the middle leg
# (column 7), sound hole downward. Module glued with the PCB hole against the wall, with a
# 0.8 mm foam ring as a seal; MEMS and components hide in the pocket.
MIC_X = gx(7) + P / 2
MIC_Y = ry(14) - MARGIN                # inner surface of the leg bottom
MIC_POCKET = (14.5, 14.5, 3.6)         # width (x) x height (z) x depth into the wall
MIC_Z = (22.4, 36.9)
MIC_HOLE, MIC_CBORE = 1.5, (3.0, 0.6)  # sound hole + counterbore from outside (diameter, depth)
# Keyholes (2 in each cover, at the same height)
KEYS = [(gx(8) + P / 2, ry(3) + P / 2), (gx(12) + P / 2, ry(3) + P / 2),
        (gx(6) + P / 2, ry(9) + P / 2), (gx(10) + P / 2, ry(9) + P / 2)]


def strip_runs():
    runs = []
    for c in range(NC):
        cur = []
        for r in range(NR):
            if (r, c) in CELLS:
                cur.append(r)
            elif cur:
                runs.append((c, cur))
                cur = []
        if cur:
            runs.append((c, cur))
    return runs


RUNS = strip_runs()


def seam_dowels():
    """Pins in the horizontal split segments, in the middle of each frame wall."""
    segs = [(-BIG, XL, YS + 2 * MARGIN), (XL, XR, YS), (XR, BIG, YS - 2 * MARGIN)]
    wall = OUTLINE.difference(CAVITY)
    pts = []
    for x0, x1, y in segs:
        a = wall.intersection(LineString([(x0, y - 1), (x1, y - 1)]))
        b = wall.intersection(LineString([(x0, y + 1), (x1, y + 1)]))
        iv = lambda g: [(q.bounds[0], q.bounds[2]) for q in getattr(g, "geoms", [g]) if not q.is_empty]
        for xa0, xa1 in iv(a):                       # wall on both sides of the split line
            for xb0, xb1 in iv(b):
                lo, hi = max(xa0, xb0), min(xa1, xb1)
                if hi - lo >= 4.5:
                    pts.append(((lo + hi) / 2, y))
    return pts


DOWELS = seam_dowels()


# ---------------- PARTS ----------------
def frame(half):
    lip = split(OUTLINE.difference(CELLS_2D))[half]
    walls = split(OUTLINE.difference(CAVITY))[half]
    f = ext(lip, 0, LIP).union(ext(walls, 0, DEPTH))
    for (x, y), b in zip(BOSSES, BOSS_FEET):
        if half_of(x, y) != half:
            continue
        f = f.union(ext(b, LIP - 0.01, Z_BACK))
        f = f.cut(ext(b, Z_BACK, DEPTH + 1))   # recess for the cover tab
        f = f.cut(cq.Workplane("XY").workplane(offset=Z_BACK - INSERT_DEPTH).center(x, y)
                  .circle(INSERT_HOLE / 2).extrude(INSERT_DEPTH + 0.01))
    for x, y in DOWELS:
        for z in (10.0, 20.0, 30.0):
            sgn = 1 if half == "gora" else -1
            f = f.cut(cq.Workplane("XZ", origin=(0, y, 0)).center(x, z).circle(DOWEL / 2)
                      .extrude(-sgn * DOWEL_DEPTH))
    if half == "dol":
        # power cable from below (front leg)
        yb = ry(14) - MARGIN - WALL
        f = f.cut(cq.Workplane("XZ", origin=(0, yb - 1, 0)).center(CABLE_X, Z_WIRE)
                  .circle(3.2).extrude(-(WALL + 2)))
        # TTP223: pocket from the inside in the right body wall + marker outside
        L, H, D = TTP_POCKET
        f = f.cut(rect(TTP_X - 1, TTP_X + D, TTP_Y - L / 2, TTP_Y + L / 2, TTP_Z[0], TTP_Z[1]))
        xo = TTP_X + WALL
        zc = (TTP_Z[0] + TTP_Z[1]) / 2
        ring = (cq.Workplane("YZ", origin=(xo - 0.4, 0, 0)).center(TTP_Y, zc).circle(5.0).circle(3.5)
                .extrude(1.0))
        f = f.cut(ring)
        # INMP441: pocket from the inside in the leg bottom + sound hole downward
        W, H, D = MIC_POCKET
        f = f.cut(rect(MIC_X - W / 2, MIC_X + W / 2, MIC_Y - D, MIC_Y + 1, MIC_Z[0], MIC_Z[1]))
        zc = (MIC_Z[0] + MIC_Z[1]) / 2
        yo = MIC_Y - WALL
        f = f.cut(cq.Workplane("XZ", origin=(0, MIC_Y - D + 0.1, 0)).center(MIC_X, zc)
                  .circle(MIC_HOLE / 2).extrude(WALL))
        f = f.cut(cq.Workplane("XZ", origin=(0, yo - 0.01, 0)).center(MIC_X, zc)
                  .circle(MIC_CBORE[0] / 2).extrude(-MIC_CBORE[1]))
    return f.clean()


def fit_area(inner, notches):
    """Outline of the parts inserted from the back (front, dividers, LED plate) with FIT_CLR clearance."""
    return inner.buffer(-FIT_CLR, **MIT).difference(notches.buffer(FIT_CLR, **MIT))


def front(half):
    """(transparent part, black lines) - one two-colour object, face down."""
    hw = LINE_W / 2
    lines = []
    for r, c in CELLS:
        if (r, c + 1) in CELLS:
            x = gx(c + 1)
            lines.append(box(x - hw, ry(r) - hw, x + hw, ry(r) + P + hw))
        if (r + 1, c) in CELLS:
            y = ry(r)
            lines.append(box(gx(c) - hw, y - hw, gx(c + 1) + hw, y + hw))
    plate = split(fit_area(INNER, NOTCHES), LINE_W / 2)[half]
    ln = unary_union(lines).intersection(plate)
    clear = ext(plate, 0, FRONT_T).cut(ext(ln, 0, LINE_D))
    return clear.clean(), ext(ln, 0, LINE_D)


def grid(half):
    holes = unary_union([cell(r, c, PART_T / 2) for r, c in CELLS])
    return ext(split(fit_area(INNER, NOTCHES).difference(holes), PART_T / 2)[half], 0, GRID_DEPTH).clean()


def led_plate(half):
    shape = fit_area(INNER, NOTCHES)
    for c, rs in RUNS:
        x = gx(c) + P / 2
        y0, y1 = ry(max(rs)), ry(min(rs)) + P
        # wire notches: from the strip cut line (pads) outward, open to the plate edge
        shape = shape.difference(box(x - HOLE_W / 2, y0 - HOLE_OUT, x + HOLE_W / 2, y0 + HOLE_IN))
        shape = shape.difference(box(x - HOLE_W / 2, y1 - HOLE_IN, x + HOLE_W / 2, y1 + HOLE_OUT))
    p = ext(split(shape)[half], 0, LEDPLATE_T)
    for c, rs in RUNS:
        x = gx(c) + P / 2
        y0, y1 = ry(max(rs)), ry(min(rs)) + P
        p = p.cut(rect(x - STRIP_W / 2, x + STRIP_W / 2, y0 - MARGIN, y1 + MARGIN, -1, STRIP_D))
    # positioning marker: groove across the whole plate on the middle strip cut line
    rows = sorted({r for r, c in CELLS if half_of(gx(c) + P / 2, ry(r) + P / 2) == half})
    ym = ry((rows[0] + rows[-1] + 1) // 2 - 1)
    p = p.cut(rect(-BIG, BIG, ym - MARK_W / 2, ym + MARK_W / 2, -1, MARK_D))
    return p.clean()


def ribs(half):
    """Interrupted pressing ribs (gaps for wires between columns)."""
    avoid = [box(-62, 44, 32, 90)]                                  # electronics
    avoid += [box(x - 9, y - 9, x + 9, y + 9) for x, y in BOSSES]
    avoid += [box(x - 7, y - 7, x + 7, y + 16) for x, y in KEYS]
    avoid += [box(CABLE_X - 12, -6, CABLE_X + 12, 22)]
    avoid += [box(TTP_X - 14, TTP_Y - 12, TTP_X + 6, TTP_Y + 12)]
    avoid += [box(MIC_X - 12, MIC_Y - 6, MIC_X + 12, MIC_Y + 14)]
    avoid += [box(gx(c) + P / 2 - 6, y - 6, gx(c) + P / 2 + 6, y + 6)
              for c, rs in RUNS for y in (ry(max(rs)), ry(min(rs)) + P)]
    area = split(INNER.buffer(-6, **MIT))[half].difference(unary_union(avoid))
    out = []
    for c in range(1, NC, 2):
        x = gx(c)
        ln = area.intersection(LineString([(x, -50), (x, 300)]))
        for g in getattr(ln, "geoms", [ln]):
            if g.is_empty or g.length < 8:
                continue
            _, ya, _, yb = g.bounds
            y = ya
            while y < yb - 8:
                out.append((x, y, min(y + 18, yb)))
                y += 30
    return out


def back_cover(half):
    """Locally: z = 0 inner side, z = BACK_T wall side."""
    tabs = [f.buffer(-0.15, **MIT) for (x, y), f in zip(BOSSES, BOSS_FEET) if half_of(x, y) == half]
    c = ext(unary_union([split(INNER)[half]] + tabs), 0, BACK_T)
    rib_h = CAVITY_BACK - 0.2
    for x, y0, y1 in ribs(half):
        c = c.union(rect(x - 1.5, x + 1.5, y0, y1, -rib_h, 0))
    for x, y in BOSSES:
        if half_of(x, y) != half:
            continue
        c = c.cut(cq.Workplane("XY").center(x, y).circle(1.7).extrude(BACK_T))
        # cone for an M3 x 8 DIN 7991 screw (6 mm head)
        c = c.cut(cq.Solid.makeCone(1.7, 3.3, 1.6, pnt=cq.Vector(x, y, BACK_T - 1.6)))
    for x, y in KEYS:
        if half_of(x, y) != half:
            continue
        c = c.cut(cq.Workplane("XY").center(x, y).circle(4.5).extrude(BACK_T))
        c = c.cut(rect(x - 2.25, x + 2.25, y, y + 10, 0, BACK_T))
    if half == "dol":
        for (x, y, w, h), d in ((PERF, 2.0), (ESP, 1.2)):
            c = c.cut(rect(x - w / 2, x + w / 2, y - h / 2, y + h / 2, 0, d))
            # corner clips (locate the board, 2 mm above the pocket)
            for sx in (-1, 1):
                for sy in (-1, 1):
                    cx, cy = x + sx * (w / 2 + 1), y + sy * (h / 2 + 1)
                    c = c.union(rect(cx - 1, cx + 1, cy - 1, cy + 1, -2.0, 0))
        # posts for a cable tie (power cable strain relief)
        for sx in (-1, 1):
            c = c.union(rect(CABLE_X + sx * 6 - 1.5, CABLE_X + sx * 6 + 1.5, 10, 13, -5.0, 0))
    return c.clean()


# ---------------- LED MAP (physical order, as in data.json) ----------------
def ledmap():
    phys = []
    for i, (c, rs) in enumerate(RUNS):
        seq = rs if i % 2 == 0 else rs[::-1]     # first column top to bottom
        phys += [(r, c) for r in seq]
    m = [-1] * (NC * NR)
    for idx, (r, c) in enumerate(phys):
        m[r * NC + c] = idx
    return {"n": "Jednorozec A80 16x15", "width": NC, "height": NR, "map": m}


COLORS = {"rama": (0.96, 0.70, 0.78), "pokrywa": (0.96, 0.70, 0.78),
          "front": (0.92, 0.92, 0.88), "linie": (0.08, 0.08, 0.08),
          "przegrody": (0.97, 0.97, 0.97), "plyta": (0.92, 0.92, 0.92)}


HALF_NAME = {"gora": "top", "dol": "bottom"}     # English prefixes for the exported file names


def build():
    parts = {}
    for half in ("gora", "dol"):
        h = HALF_NAME[half]
        clear, lines = front(half)
        parts[f"{h}_frame_PETG_sakura_pink"] = ("rama", frame(half), 0.0)
        parts[f"{h}_front_PETG_natural"] = ("front", clear, Z_FRONT)
        parts[f"{h}_front_lines_PETG_CF"] = ("linie", lines, Z_FRONT)
        parts[f"{h}_dividers_PETG_white"] = ("przegrody", grid(half), Z_GRID)
        parts[f"{h}_LED_plate_PETG_white"] = ("plyta", led_plate(half), Z_LED)
        parts[f"{h}_cover_PETG_sakura_pink"] = ("pokrywa", back_cover(half), Z_BACK)
    # The model is computed "from the back" (x as in the drawing, front at z = 0 facing -z), so we mirror it
    # in x: looking at the lamp front, the unicorn stands as in the drawing (head on the right).
    return {n: (k, wp.mirror("YZ"), z) for n, (k, wp, z) in parts.items()}


def main():
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "model_A80")
    os.makedirs(out, exist_ok=True)
    parts = build()
    asm = cq.Assembly(name="unicorn_A80")
    info = {}
    for name, (kind, wp, z) in parts.items():
        cq.exporters.export(wp, os.path.join(out, f"{name}.step"))
        pr = wp
        if kind == "pokrywa":                    # for printing: wall side on the bed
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
    asm.save(os.path.join(out, "unicorn_A80_assembly.step"))
    with open(os.path.join(out, "ledmap.json"), "w") as fh:
        json.dump(ledmap(), fh)
    with open(os.path.join(out, "_parts.json"), "w") as fh:
        json.dump({"czesci": info, "kolki": DOWELS, "slupki": BOSSES}, fh, indent=1)
    w = OUTLINE.bounds
    print(f"Lamp {w[2]-w[0]:.0f} x {w[3]-w[1]:.0f} x {DEPTH:.0f} mm, LED {len(CELLS)}, strip pieces {len(RUNS)}, pins {len(DOWELS)*3}")


if __name__ == "__main__":
    main()
