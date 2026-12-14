"""
Cripolampa - lampa w ksztalcie glowy creepera, model parametryczny (CadQuery).

Uruchomienie:  python3 cripolampa.py [S|L]
Wynik: katalog out_<wariant>/ z plikami STEP (do Fusion 360) i STL (do druku).

Uklad wspolrzednych zlozenia: X - szerokosc, Z - wysokosc, Y - glebokosc
(front lampy w plaszczyznie Y=0, patrzy w strone -Y). Kazda czesc jest tez
eksportowana osobno w orientacji do druku.
"""
import os
import sys
import random
import cadquery as cq

VARIANT = (sys.argv[1] if len(sys.argv) > 1 else "S").upper()

# ---------------- PARAMETRY ----------------
N = 8                                   # piksele w rzedzie/kolumnie
if VARIANT == "S":
    P = 1000 / 60                       # rozstaw = pasek 60 LED/m -> 16.667 mm
    GRID_DEPTH = 15.0                   # glebokosc przegrod (odleglosc LED-dyfuzor)
    LINE = 1.6                          # szerokosc czarnej linii na froncie
else:
    P = 1000 / 30                       # pasek 30 LED/m -> 33.333 mm
    GRID_DEPTH = 30.0
    LINE = 2.0

FACE = N * P                            # widoczne pole twarzy
FRONT_T = 1.6                           # grubosc frontu (dyfuzor)
PART_T = 1.2                            # grubosc przegrod wewnetrznych
SHELL_W = 3.0                           # grubosc scianek obudowy
LIP = 2.0                               # kolnierz z przodu obudowy (grubosc)
CLR = 0.1                               # luz na strone dla wkladow
CAV = FACE + 4.0                        # wnetrze obudowy (kolnierz zachodzi 2 mm)
INSERT = CAV - 2 * CLR                  # wymiar frontu, kratownicy, plyty LED
OUTER = CAV + 2 * SHELL_W               # zewnetrzny wymiar glowy
DEPTH = OUTER                           # szescian
LEDPLATE_T = 2.4
STRIP_W = 10.6                          # kanal na pasek 10 mm
STRIP_D = 0.6
BACK_T = 3.0
POST = 9.0                              # slupki w rogach pod wkrety pokrywy
INSERT_HOLE = 4.2                       # otwor pod wtopke M3
INSERT_DEPTH = 6.0
STRIPS = "V"                            # "V" = paski pionowe (kolumny), "H" = poziome (rzedy)

Z_FRONT = LIP                           # front wklada sie za kolnierz
Z_GRID = Z_FRONT + FRONT_T
Z_LED = Z_GRID + GRID_DEPTH
Z_POST = Z_LED + LEDPLATE_T
Z_BACK = DEPTH - BACK_T

# twarz creepera (wiersz 0 = gora), 1 = ciemny piksel (oczy/usta)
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


# ---------------- CZESCI (lezace w XY, Z = grubosc, przod na Z=0) ----------------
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
    # kanaly na paski po stronie frontu (Z=0)
    if vert:
        ch = cq.Workplane("XY").pushPoints([(x, 0) for x in lines]).rect(STRIP_W, FACE + 2)
    else:
        ch = cq.Workplane("XY").pushPoints([(0, y) for y in lines]).rect(FACE + 2, STRIP_W)
    p = p.cut(ch.extrude(STRIP_D))
    # szczeliny na mostki przewodow na koncach paskow + otwor centralny na zasilanie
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
    s = s.cut(cq.Workplane("XY").rect(FACE, FACE).extrude(LIP))  # okno twarzy
    # slupki w rogach z otworami pod wtopki M3
    posts = (cq.Workplane("XY").workplane(offset=Z_POST)
             .pushPoints(post_points()).rect(POST, POST).extrude(Z_BACK - Z_POST))
    holes = (cq.Workplane("XY").workplane(offset=Z_BACK - INSERT_DEPTH)
             .pushPoints(post_points()).circle(INSERT_HOLE / 2).extrude(INSERT_DEPTH))
    # skosy 45 st. pod slupkami, zeby drukowaly sie bez podpor (obudowa lezy kolnierzem w dol)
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
    """Tekstura creepera: piksele w 2 dodatkowych odcieniach zieleni,
    wpuszczone 0.8 mm w zewnetrzne sciany (do druku wielokolorowego)."""
    rnd = random.Random(seed)
    d = 0.8
    sp = OUTER / N
    shade = {1: [], 2: []}
    # sciany: (normalna, funkcja tworzaca kostke)
    for face in ("left", "right", "top", "bottom"):
        for i in range(N):            # wzdluz glebokosci
            for j in range(N):        # wzdluz krawedzi
                v = rnd.random()
                k = 1 if v < 0.30 else (2 if v < 0.45 else 0)
                if not k:
                    continue
                g = 0.05                  # odstep, zeby piksele nie stykaly sie krawedziami
                zc = (i + 0.5) * sp
                lo = (j - N / 2) * sp + g
                hi = lo + sp - 2 * g
                if face in ("left", "right"):
                    x = (-1 if face == "left" else 1) * (OUTER / 2 - d / 2)
                    b = cq.Workplane("XY").box(d, hi - lo, sp - 2 * g).translate((x, (lo + hi) / 2, zc))
                else:
                    # rogi naleza do scian bocznych - przycinamy, zeby bryly sie nie nakladaly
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
    # otwory pod wkrety M3 z poglebieniem (od zewnatrz, Z=BACK_T)
    c = c.cut(cq.Workplane("XY").pushPoints(post_points()).circle(1.7).extrude(BACK_T))
    c = c.cut(cq.Workplane("XY").workplane(offset=BACK_T - 1.8)
              .pushPoints(post_points()).circle(3.1).extrude(1.8))
    # gniazdo DC 5.5/2.1 (panelowe, 8 mm) i przycisk 7 mm
    c = c.cut(cq.Workplane("XY").center(-INSERT / 4, -INSERT / 4).circle(4.0).extrude(BACK_T))
    c = c.cut(cq.Workplane("XY").center(INSERT / 4, -INSERT / 4).circle(3.5).extrude(BACK_T))
    # kratka wentylacyjna
    slots = [(0, INSERT / 4 + i * 5.0 - 10) for i in range(5)]
    c = c.cut(cq.Workplane("XY").pushPoints(slots).slot2D(INSERT / 3, 2.4).extrude(BACK_T))
    # dystanse pod plytke sterownika (M2.5, rozstaw 40 x 30) od strony wnetrza (Z=0)
    sp = [(x, y) for x in (-20, 20) for y in (-15, 15)]
    st = (cq.Workplane("XY").pushPoints(sp).circle(3.0).extrude(-6.0)
          .faces("<Z").workplane().pushPoints(sp).hole(2.2, 6.0))
    return c.union(st)


# ---------------- ZLOZENIE I EKSPORT ----------------
def place(wp, z):
    """Z czesci lezacej (Z=grubosc) do zlozenia: glebokosc -> +Y, gora -> +Z."""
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

    print(f"Wariant {VARIANT}: piksel {P:.2f} mm, twarz {FACE:.1f} mm, glowa {OUTER:.1f} mm")
    print("Pliki w", out)


if __name__ == "__main__":
    main()
