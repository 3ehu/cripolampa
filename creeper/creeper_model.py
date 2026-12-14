"""
Cripolampa - creeper "whole figure", print-ready 3D model (same standard as the unicorn A80).

Silhouette: 10 x 20 pixel grid at 16.7 mm (WS2812B strip 60 LED/m), 148 LEDs:
  head 8 x 8, body 6 x 12, feet 3 x 3 sticking out to the sides. Lamp 187 x 363 x 40 mm, wall mounted.

Construction (from the front):
  frame           green PETG         10 mm outline, 2 mm flange
  front           natural PETG 1.6 mm + black 0.8 mm pixel grid in black PETG (two-colour)
  dividers        white PETG, 24 mm (LED to diffuser distance)
  LED plate       white PETG, 10.6 mm channels for 10 mm IP30 strip
  back cover      green PETG, ribs press the LED plate, pockets for electronics
Electronics in the body: ESP32-S3 SuperMini + board with 74AHCT125N (DIP-14), optional
TTP223 in a pocket in the right body wall (touch through 1.4 mm of wall) and an INMP441 microphone
in a pocket in the left body wall (1.5 mm sound hole to the side).

The lamp does not fit on a 256 mm bed in one piece (363 mm tall), so every part comes
in two segments: HEAD (153 x 153 mm) and BODY with feet (187 x 210 mm). The split runs
along the black wall between head and body, so no pixel is cut.
The head stands on the body walls on 4 pins of 3 mm (CA glue / epoxy).

Run: python3 creeper_model.py      (CadQuery 2.x, shapely)
Output: model/  STEP (assembly + parts), STL for printing (in print orientation).
"""
import os
import json
import cadquery as cq
from shapely.geometry import box, LineString, Polygon
from shapely.ops import unary_union

# ---------------- SILHOUETTE ----------------
P = 1000 / 60
NG, ROWS = 10, 20        # columns 0..9, rows 0..19 (from the top)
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

# ---------------- PARAMETERS (as in A80) ----------------
DEPTH = 40.0
LIP = 2.0
MARGIN = 5.0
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
INSERT_HOLE, INSERT_DEPTH = 4.2, 6.0
DOWEL = 3.1
DOWEL_HEAD, DOWEL_BODY = 4.0, 8.0     # depth of the 3 x 12 pin holes (head / body)

Z_FRONT = LIP
Z_GRID = Z_FRONT + FRONT_T
Z_BACK = DEPTH - BACK_T
Z_LED = Z_BACK - CAVITY_BACK - LEDPLATE_T
GRID_DEPTH = Z_LED - Z_GRID
Z_WIRE = Z_LED + LEDPLATE_T + CAVITY_BACK / 2
Z_BOSS = Z_LED + LEDPLATE_T + 0.2

MIT = dict(join_style="mitre", mitre_limit=2.0)
BIG = 1000
JOINT_Y = (ROWS - HEAD_ROWS) * P       # top of the body = bottom of the head wall


def gx(g):               # left edge of column g (mm), front view
    return (g - NG / 2) * P


def ry(r):               # bottom edge of row r; head raised by the outline above the body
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
    wp = cq.Workplane("XY").add(solids[0])
    for s in solids[1:]:
        wp = wp.union(cq.Workplane("XY").add(s))
    return wp


# ---------------- SEGMENTS ----------------
class Seg:
    def __init__(self, name, cells, clip_top):
        self.name, self.cells = name, cells
        c2d = unary_union([cell(r, g) for r, g in cells])
        outline = Polygon(c2d.buffer(MARGIN + WALL, **MIT).exterior)
        cavity = c2d.buffer(MARGIN, **MIT)
        if clip_top:      # body: closed at the top by the bottom wall of the head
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

# Bosses for the cover screws: (row, column, side), at the side edge of a pixel.
# The boss stands in the flange band (outside the pixel) and merges into the frame wall over the full depth;
# front, dividers and LED plate have cut-outs there, so they slide in from the back without
# catching. Insert on the interior / wall boundary, the cover has a tab in a recess of the wall.
BOSS_IN, BOSS_OUT = 1.1, 9.0            # boss reach from the pixel edge (mm)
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


# Electronics on the body cover (pockets, hot glue / double-sided tape)
PERF = (-24.0, 120.0, 41.0, 31.0)      # 40 x 30 perfboard with 74AHCT125N (x, y, width, height)
ESP = (25.0, 120.0, 23.5, 19.0)        # ESP32-S3 SuperMini 22.5 x 18
CABLE_X = 0.0                          # power cable from below, between the feet, 6.4 mm hole
# TTP223 touch sensor (optional): pocket in the right body wall, at the height of row 12
TTP_Y = ry(12) + P / 2
TTP_X = gx(BODY_G[1] + 1) + MARGIN     # inner wall surface
TTP_POCKET = (16.0, 11.5, 3.6)         # length (y) x height (z) x depth into the wall
TTP_Z = (25.0, 36.5)
# INMP441 I2S microphone (optional, WLED audio effects): pocket from the inside in the left body wall,
# at the TTP223 height (mirrored), sound hole to the side. Module glued with the PCB hole against the
# wall, with a 0.8 mm foam ring as a seal; MEMS and components hide in the pocket.
MIC_Y = TTP_Y
MIC_X = -TTP_X                          # inner surface of the left wall
MIC_POCKET = (14.5, 14.5, 3.6)         # length (y) x height (z) x depth into the wall
MIC_Z = (22.4, 36.9)
MIC_HOLE, MIC_CBORE = 1.5, (3.0, 0.6)  # sound hole + counterbore from outside (diameter, depth)
# Keyholes (2 in each cover, at the same height)
KEYS = {"glowa": [(gx(2) + P / 2, ry(2) + P / 2), (gx(7) + P / 2, ry(2) + P / 2)],
        "tulow": [(gx(3) + P / 2, ry(10) + P / 2), (gx(6) + P / 2, ry(10) + P / 2)]}
# Head/body pins: middle of the body side walls, at two heights
DOWEL_X = gx(BODY_G[1] + 1) + MARGIN + WALL / 2
DOWELS = [(sx * DOWEL_X, z) for sx in (-1, 1) for z in (12.0, 30.0)]
WIRE_PASS = (-6.0, 6.0, Z_LED + LEDPLATE_T + 0.5, Z_BACK - 0.5)   # wire pass-through head <-> body


def boss_notch(seg):
    """Cut-outs (2D) for the bosses in parts inserted from the back: front, dividers, LED plate."""
    return unary_union([f.buffer(NOTCH_CLR, **MIT) for f in boss_feet(seg)])


# ---------------- PARTS ----------------
def frame(seg):
    lip = seg.outline.difference(seg.c2d)
    walls = seg.outline.difference(seg.cavity)
    f = ext(lip, 0, LIP).union(ext(walls, 0, DEPTH))
    for (x, y, s, edge), b in zip(bosses(seg), boss_feet(seg)):
        f = f.union(ext(b, LIP - 0.01, Z_BACK))
        f = f.cut(ext(b, Z_BACK, DEPTH + 1))          # recess for the cover tab
        f = f.cut(cq.Workplane("XY").workplane(offset=Z_BACK - INSERT_DEPTH).center(x, y)
                  .circle(INSERT_HOLE / 2).extrude(INSERT_DEPTH + 0.01))
    if seg.name == "glowa":
        # bottom of the head: wire pass-through and pin holes (upward)
        x0, x1, z0, z1 = WIRE_PASS
        f = f.cut(rect(x0, x1, JOINT_Y - 1, JOINT_Y + WALL + 1, z0, z1))
        for x, z in DOWELS:
            f = f.cut(cq.Workplane("XZ", origin=(0, JOINT_Y, 0)).center(x, z).circle(DOWEL / 2)
                      .extrude(-DOWEL_HEAD))
    else:
        for x, z in DOWELS:
            f = f.cut(cq.Workplane("XZ", origin=(0, JOINT_Y, 0)).center(x, z).circle(DOWEL / 2)
                      .extrude(DOWEL_BODY))
        # power cable from below (between the feet)
        yb = ry(ROWS - 1) - MARGIN - WALL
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
        # INMP441: pocket from the inside in the left body wall + sound hole to the side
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
    """Outline of the parts inserted from the back (front, dividers, LED plate) with FIT_CLR clearance."""
    return inner.buffer(-FIT_CLR, **MIT).difference(notches.buffer(FIT_CLR, **MIT))


def front(seg):
    """(transparent part, black lines) - one two-colour object, face down."""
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
        # wire notches: from the strip cut line (pads) outward, open to the plate edge
        shape = shape.difference(box(x - HOLE_W / 2, y0 - HOLE_OUT, x + HOLE_W / 2, y0 + HOLE_IN))
        shape = shape.difference(box(x - HOLE_W / 2, y1 - HOLE_IN, x + HOLE_W / 2, y1 + HOLE_OUT))
    p = ext(shape, 0, LEDPLATE_T)
    for g, rs in seg.runs:
        x = gx(g) + P / 2
        y0, y1 = ry(max(rs)), ry(min(rs)) + P
        p = p.cut(rect(x - STRIP_W / 2, x + STRIP_W / 2, y0 - MARGIN, y1 + MARGIN, -1, STRIP_D))
    # positioning marker: groove across the whole plate on the middle strip cut line
    rows = sorted({r for r, g in seg.cells})
    ym = ry((rows[0] + rows[-1] + 1) // 2 - 1)
    p = p.cut(rect(-BIG, BIG, ym - MARK_W / 2, ym + MARK_W / 2, -1, MARK_D))
    return p.clean()


def ribs(seg):
    """Interrupted pressing ribs (gaps for wires between columns)."""
    avoid = [box(x - 9, y - 9, x + 9, y + 9) for x, y, _, _ in bosses(seg)]
    avoid += [box(x - 7, y - 7, x + 7, y + 16) for x, y in KEYS[seg.name]]
    avoid += [box(gx(g) + P / 2 - 6, y - 6, gx(g) + P / 2 + 6, y + 6)
              for g, rs in seg.runs for y in (ry(max(rs)), ry(min(rs)) + P)]
    if seg.name == "glowa":
        avoid += [box(-14, JOINT_Y - 1, 14, JOINT_Y + 22)]                 # wire pass-through
    else:
        avoid += [box(PERF[0] - PERF[2] / 2 - 5, PERF[1] - PERF[3] / 2 - 5,
                      ESP[0] + ESP[2] / 2 + 5, PERF[1] + PERF[3] / 2 + 5)]  # electronics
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
    """Locally: z = 0 inner side, z = BACK_T wall side."""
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
            for sx in (-1, 1):                    # corner clips locate the board
                for sy in (-1, 1):
                    cx, cy = x + sx * (w / 2 + 1), y + sy * (h / 2 + 1)
                    c = c.union(rect(cx - 1, cx + 1, cy - 1, cy + 1, -2.0, 0))
        for sx in (-1, 1):                        # posts for a cable tie (strain relief)
            c = c.union(rect(CABLE_X + sx * 6 - 1.5, CABLE_X + sx * 6 + 1.5, 10, 13, -5.0, 0))
    return c.clean()


# ---------------- LED MAP (2026-12-09: start in the right foot, looking at the front) ----------------
# Strip: right foot (bottom) -> vertical serpentine column by column to the left through feet and body -> last
# column of the left foot -> pass-through -> right column of the head (bottom) -> serpentine to the left through the head.
def ledmap():
    phys = []
    for seg in (SEG_BODY, SEG_HEAD):             # controller in the body: body first, then head
        cols = {}
        for r, g in seg.cells:
            cols.setdefault(g, []).append(r)
        for i, g in enumerate(sorted(cols, reverse=True)):   # from the right column (looking at the front)
            rs = sorted(cols[g], reverse=True)   # from bottom to top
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
        s = {"glowa": "head", "tulow": "body"}[seg.name]     # English prefix for the exported file names
        parts[f"{s}_frame_PETG_green"] = ("rama", frame(seg), 0.0)
        parts[f"{s}_front_PETG_natural"] = ("front", clear, Z_FRONT)
        parts[f"{s}_front_lines_PETG_black"] = ("linie", lines, Z_FRONT)
        parts[f"{s}_dividers_PETG_white"] = ("przegrody", grid(seg), Z_GRID)
        parts[f"{s}_LED_plate_PETG_white"] = ("plyta", led_plate(seg), Z_LED)
        parts[f"{s}_cover_PETG_green"] = ("pokrywa", back_cover(seg), Z_BACK)
    # The model is computed in the "as in the drawing" frame, and the front at z = 0 faces -z, so we mirror it
    # in x: looking at the lamp front, the TTP223 is in the right wall (as in A80).
    return {n: (k, wp.mirror("YZ"), z) for n, (k, wp, z) in parts.items()}


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    out = os.path.join(here, "model")
    os.makedirs(out, exist_ok=True)
    parts = build()
    asm = cq.Assembly(name="creeper")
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
    asm.save(os.path.join(out, "creeper_assembly.step"))
    lm = ledmap()
    with open(os.path.join(out, "ledmap.json"), "w") as fh:
        json.dump(lm, fh)
    mir = lambda p: [-p[0], p[1]]
    with open(os.path.join(out, "_parts.json"), "w") as fh:
        json.dump({"czesci": info,
                   "kolki_xz": [mir(d) for d in DOWELS], "kolki_y": JOINT_Y,
                   "slupki": {s.name: [mir(b) for b in bosses(s)] for s in SEGS}}, fh, indent=1)
    w = SEG_BODY.outline.bounds
    print(f"Lamp {w[2]-w[0]:.0f} x {SEG_HEAD.outline.bounds[3]-w[1]:.0f} x {DEPTH:.0f} mm, LED {len(CELLS)}, "
          f"strip pieces {len(SEG_HEAD.runs) + len(SEG_BODY.runs)}")


if __name__ == "__main__":
    main()
