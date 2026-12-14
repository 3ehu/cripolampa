"""
Cripolampa - creeper head lamp, parametric model (CadQuery).

Run:  python3 cripolampa.py [S|L]
Output: out_<variant>/ folder with STEP files (for Fusion 360) and STL files (for printing).

Assembly coordinates: X - width, Z - height, Y - depth
(lamp front in the Y=0 plane, facing -Y). Each part is also
exported separately in print orientation.
"""
import os
import sys
import random
import cadquery as cq

VARIANT = (sys.argv[1] if len(sys.argv) > 1 else "S").upper()

# ---------------- PARAMETERS ----------------
N = 8                                   # pixels per row/column
if VARIANT == "S":
    P = 1000 / 60                       # pitch = 60 LED/m strip -> 16.667 mm
    GRID_DEPTH = 15.0                   # divider depth (LED to diffuser distance)
    LINE = 1.6                          # width of the black line on the front
else:
    P = 1000 / 30                       # 30 LED/m strip -> 33.333 mm
    GRID_DEPTH = 30.0
    LINE = 2.0

FACE = N * P                            # visible face area
FRONT_T = 1.6                           # front thickness (diffuser)
PART_T = 1.2                            # inner divider thickness
SHELL_W = 3.0                           # housing wall thickness
LIP = 2.0                               # flange at the front of the housing (thickness)
CLR = 0.1                               # clearance per side for inserts
CAV = FACE + 4.0                        # housing interior (flange overlaps 2 mm)
INSERT = CAV - 2 * CLR                  # size of front, divider grid, LED plate
OUTER = CAV + 2 * SHELL_W               # outer size of the head
DEPTH = OUTER                           # cube
LEDPLATE_T = 2.4
STRIP_W = 10.6                          # channel for the 10 mm strip
STRIP_D = 0.6
BACK_T = 3.0
POST = 9.0                              # corner bosses for the cover screws
INSERT_HOLE = 4.2                       # hole for an M3 heat-set insert
INSERT_DEPTH = 6.0
STRIPS = "V"                            # "V" = vertical strips (columns), "H" = horizontal (rows)

Z_FRONT = LIP                           # the front goes in behind the flange
Z_GRID = Z_FRONT + FRONT_T
Z_LED = Z_GRID + GRID_DEPTH
Z_POST = Z_LED + LEDPLATE_T
Z_BACK = DEPTH - BACK_T

# creeper face (row 0 = top), 1 = dark pixel (eyes/mouth)
FACE_MAP = [
    "........",
    "........",
    ".XX..XX.",
    ".XX..XX.",
    "...XX...",
    "..XXXX..",
    "..XXXX..",
    "..X..X..",
]


def centers():
    for r in range(N):
        for c in range(N):
            x = (c - (N - 1) / 2) * P
            y = ((N - 1) / 2 - r) * P
            yield r, c, x, y


# ---------------- PARTS (lying in XY, Z = thickness, front at Z=0) ----------------
def front_parts():
    plate = cq.Workplane("XY").rect(INSERT, INSERT).extrude(FRONT_T)
    px = P - LINE
    pts = [(x, y) for _, _, x, y in centers()]
    pixels = cq.Workplane("XY").pushPoints(pts).rect(px, px).extrude(FRONT_T)
    black = plate.cut(pixels)
    return black, pixels


def grid_insert():
    box = cq.Workplane("XY").rect(INSERT, INSERT).extrude(GRID_DEPTH)
    cell = P - PART_T
    pts = [(x, y) for _, _, x, y in centers()]
    return box.cut(cq.Workplane("XY").pushPoints(pts).rect(cell, cell).extrude(GRID_DEPTH))


def led_plate():
    p = cq.Workplane("XY").rect(INSERT, INSERT).extrude(LEDPLATE_T)
    lines = [(i - (N - 1) / 2) * P for i in range(N)]
    vert = STRIPS == "V"
    # strip channels on the front side (Z=0)
    if vert:
        ch = cq.Workplane("XY").pushPoints([(x, 0) for x in lines]).rect(STRIP_W, FACE + 2)
    else:
        ch = cq.Workplane("XY").pushPoints([(0, y) for y in lines]).rect(FACE + 2, STRIP_W)
    p = p.cut(ch.extrude(STRIP_D))
    # slots for wire jumpers at the strip ends + central hole for power
    e = FACE / 2 - 3.0
    if vert:
        slots = cq.Workplane("XY").pushPoints([(x, s * e) for x in lines for s in (-1, 1)]).rect(6.0, 3.0)
    else:
        slots = cq.Workplane("XY").pushPoints([(s * e, y) for y in lines for s in (-1, 1)]).rect(3.0, 6.0)
    p = p.cut(slots.extrude(LEDPLATE_T))
    p = p.cut(cq.Workplane("XY").circle(4.0).extrude(LEDPLATE_T))
    return p


def post_points():
    o = CAV / 2 - POST / 2
    return [(sx * o, sy * o) for sx in (-1, 1) for sy in (-1, 1)]


def shell():
    s = cq.Workplane("XY").rect(OUTER, OUTER).extrude(DEPTH)
    s = s.cut(cq.Workplane("XY").workplane(offset=LIP).rect(CAV, CAV).extrude(DEPTH))
    s = s.cut(cq.Workplane("XY").rect(FACE, FACE).extrude(LIP))  # face window
    # corner bosses with holes for M3 inserts
    posts = (cq.Workplane("XY").workplane(offset=Z_POST)
             .pushPoints(post_points()).rect(POST, POST).extrude(Z_BACK - Z_POST))
    holes = (cq.Workplane("XY").workplane(offset=Z_BACK - INSERT_DEPTH)
             .pushPoints(post_points()).circle(INSERT_HOLE / 2).extrude(INSERT_DEPTH))
    # 45 deg chamfers under the bosses so they print without supports (housing lies flange down)
    c0 = CAV / 2 - 0.3
    for sx in (-1, 1):
        for sy in (-1, 1):
            o = CAV / 2 - POST / 2
            g = (cq.Workplane("XY").workplane(offset=Z_POST - POST)
                 .center(sx * c0, sy * c0).rect(0.6, 0.6)
                 .workplane(offset=POST).center(sx * (o - c0), sy * (o - c0)).rect(POST, POST)
                 .loft())
            posts = posts.union(g)
    return s.union(posts).cut(holes)


def shell_shades(seed=7):
    """Creeper texture: pixels in 2 extra shades of green,
    inset 0.8 mm into the outer walls (for multi-colour printing)."""
    rnd = random.Random(seed)
    d = 0.8
    sp = OUTER / N
    shade = {1: [], 2: []}
    # walls: (normal, function that builds the block)
    for face in ("left", "right", "top", "bottom"):
        for i in range(N):            # along the depth
            for j in range(N):        # along the edge
                v = rnd.random()
                k = 1 if v < 0.30 else (2 if v < 0.45 else 0)
                if not k:
                    continue
                g = 0.05                  # gap so the pixels don't touch at the edges
                zc = (i + 0.5) * sp
                lo = (j - N / 2) * sp + g
                hi = lo + sp - 2 * g
                if face in ("left", "right"):
                    x = (-1 if face == "left" else 1) * (OUTER / 2 - d / 2)
                    b = cq.Workplane("XY").box(d, hi - lo, sp - 2 * g).translate((x, (lo + hi) / 2, zc))
                else:
                    # corners belong to the side walls - trim so the solids don't overlap
                    lim = OUTER / 2 - d - g
                    lo, hi = max(lo, -lim), min(hi, lim)
                    y = (1 if face == "top" else -1) * (OUTER / 2 - d / 2)
                    b = cq.Workplane("XY").box(hi - lo, d, sp - 2 * g).translate(((lo + hi) / 2, y, zc))
                shade[k].append(b)
    out = {}
    for k, boxes in shade.items():
        u = boxes[0]
        for b in boxes[1:]:
            u = u.union(b)
        out[k] = u
    return out


def back_cover():
    c = cq.Workplane("XY").rect(INSERT, INSERT).extrude(BACK_T)
    # holes for M3 screws with countersink (from outside, Z=BACK_T)
    c = c.cut(cq.Workplane("XY").pushPoints(post_points()).circle(1.7).extrude(BACK_T))
    c = c.cut(cq.Workplane("XY").workplane(offset=BACK_T - 1.8)
              .pushPoints(post_points()).circle(3.1).extrude(1.8))
    # DC 5.5/2.1 socket (panel, 8 mm) and 7 mm button
    c = c.cut(cq.Workplane("XY").center(-INSERT / 4, -INSERT / 4).circle(4.0).extrude(BACK_T))
    c = c.cut(cq.Workplane("XY").center(INSERT / 4, -INSERT / 4).circle(3.5).extrude(BACK_T))
    # ventilation grille
    slots = [(0, INSERT / 4 + i * 5.0 - 10) for i in range(5)]
    c = c.cut(cq.Workplane("XY").pushPoints(slots).slot2D(INSERT / 3, 2.4).extrude(BACK_T))
    # standoffs for the controller board (M2.5, 40 x 30 spacing) on the inside (Z=0)
    sp = [(x, y) for x in (-20, 20) for y in (-15, 15)]
    st = (cq.Workplane("XY").pushPoints(sp).circle(3.0).extrude(-6.0)
          .faces("<Z").workplane().pushPoints(sp).hole(2.2, 6.0))
    return c.union(st)


# ---------------- ASSEMBLY AND EXPORT ----------------
def place(wp, z):
    """From a lying part (Z=thickness) to the assembly: depth -> +Y, top -> +Z."""
    return wp.translate((0, 0, z)).rotate((0, 0, 0), (1, 0, 0), -90).rotate((0, 0, 0), (0, 0, 1), 0)


def main():
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), f"out_{VARIANT}")
    os.makedirs(out, exist_ok=True)

    black, clear = front_parts()
    grid = grid_insert()
    led = led_plate()
    sh = shell()
    shades = shell_shades()
    sh_base = sh.cut(shades[1]).cut(shades[2])
    back = back_cover()

    parts = {
        "front_czarna_siatka": (black, Z_FRONT, cq.Color(0.05, 0.05, 0.05)),
        "front_piksele_PETG_natural": (clear, Z_FRONT, cq.Color(0.85, 0.95, 0.85, 0.5)),
        "kratownica_przegrod": (grid, Z_GRID, cq.Color(0.95, 0.95, 0.95)),
        "plyta_LED": (led, Z_LED, cq.Color(0.9, 0.9, 0.9)),
        "obudowa_zielen_baza": (sh_base, 0, cq.Color(0.33, 0.62, 0.25)),
        "obudowa_zielen_jasna": (shades[1], 0, cq.Color(0.50, 0.80, 0.40)),
        "obudowa_zielen_ciemna": (shades[2], 0, cq.Color(0.20, 0.42, 0.16)),
        "pokrywa_tylna": (back, Z_BACK, cq.Color(0.25, 0.25, 0.25)),
    }

    asm = cq.Assembly(name=f"cripolampa_{VARIANT}")
    for name, (wp, z, col) in parts.items():
        asm.add(place(wp, z), name=name, color=col)
        cq.exporters.export(wp, os.path.join(out, f"{name}.stl"), tolerance=0.05, angularTolerance=0.2)
        cq.exporters.export(wp, os.path.join(out, f"{name}.step"))
    asm.save(os.path.join(out, f"cripolampa_{VARIANT}_zlozenie.step"))

    print(f"Variant {VARIANT}: pixel {P:.2f} mm, face {FACE:.1f} mm, head {OUTER:.1f} mm")
    print("Files in", out)


if __name__ == "__main__":
    main()
