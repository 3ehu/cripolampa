"""Wizualizacja skladania jednorozca A80: widok rozstrzelony z podpisami + GIF montazu."""
import os, sys, math
import vtk
import cadquery as cq
from PIL import Image, ImageDraw, ImageFont
import jednorozec_A80_model as M

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "model_A80")
W, H = 1700, 1150
parts = M.build()

def fnt(sz, bold=False):
    for p in ("/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf" % ("-Bold" if bold else ""),):
        if os.path.exists(p):
            return ImageFont.truetype(p, sz)
    return ImageFont.load_default()

def poly(wp):
    pd = wp.val().toVtkPolyData(0.05, 0.2)
    n = vtk.vtkPolyDataNormals(); n.SetInputData(pd); n.SetFeatureAngle(30); n.Update()
    return n.GetOutput()

def mk(pd, color, op=1.0):
    m = vtk.vtkPolyDataMapper(); m.SetInputData(pd); m.ScalarVisibilityOff()
    a = vtk.vtkActor(); a.SetMapper(m)
    p = a.GetProperty(); p.SetColor(*color); p.SetOpacity(op)
    p.SetAmbient(0.3); p.SetDiffuse(0.75); p.SetSpecular(0.1)
    return a

# --- grupy montazowe: (klucz, podpis, material, kolor) ---
GROUPS = [
    ("rama", "1. Rama (góra + dół, 6 kołków ⌀3)", "PETG Sakura Pink", M.COLORS["rama"]),
    ("front", "2. Front z siatką pikseli", "PETG naturalny + PETG-CF", M.COLORS["front"]),
    ("przegrody", "3. Kratownica przegród 24 mm", "PETG biały", M.COLORS["przegrody"]),
    ("plyta", "4. Płyta LED + taśma WS2812B", "PETG biały", M.COLORS["plyta"]),
    ("elektronika", "5. ESP32-S3 + 74AHCT125N", "elektronika", (0.15, 0.45, 0.85)),
    ("pokrywa", "6. Pokrywa tylna (12 × M3)", "PETG Sakura Pink", M.COLORS["pokrywa"]),
]
actors = {g[0]: [] for g in GROUPS}   # (actor, base_z, half)
for name, (kind, wp, z) in parts.items():
    g = "front" if kind in ("front", "linie") else kind
    col = (0.05, 0.05, 0.05) if kind == "linie" else M.COLORS[kind]
    a = mk(poly(wp), col)
    actors[g].append((a, z, name.split("_")[0]))

# tasma LED na plycie (paski z diodami), w ukladzie odbitym jak model
for c, rs in M.RUNS:
    x = -(M.gx(c) + M.P / 2)
    y0, y1 = M.ry(max(rs)), M.ry(min(rs)) + M.P
    half = "gora" if min(rs) <= 7 and max(rs) <= 7 else ("dol" if min(rs) >= 8 else "oba")
    t = cq.Workplane("XY").box(10, y1 - y0, 1.0).translate((x, (y0 + y1) / 2, M.Z_LED + 0.05))
    actors["plyta"].append((mk(poly(t), (0.97, 0.97, 0.95)), 0.0, "dol" if half != "gora" else "gora"))
    for r in rs:
        led = cq.Workplane("XY").box(5, 5, 1.6).translate((x, M.ry(r) + M.P / 2, M.Z_LED - 1.4))
        actors["plyta"].append((mk(poly(led), (0.95, 0.85, 0.55)), 0.0, "dol" if half != "gora" else "gora"))
# elektronika na pokrywie dolnej
for (x, y, w, h), col, zt in ((M.PERF, (0.15, 0.55, 0.25), 1.6), (M.ESP, (0.15, 0.3, 0.75), 1.2)):
    b = cq.Workplane("XY").box(w - 1, h - 1, zt).translate((-x, y, M.Z_BACK + 2.0 - zt / 2 - 0.0 if w > 30 else M.Z_BACK + 1.2 - zt / 2))
    actors["elektronika"].append((mk(poly(b), col), 0.0, "dol"))
chip = cq.Workplane("XY").box(19, 6.5, 4).translate((-M.PERF[0], M.PERF[1], M.Z_BACK + 2.0 - 1.6 - 2))
actors["elektronika"].append((mk(poly(chip), (0.1, 0.1, 0.1)), 0.0, "dol"))
usb = cq.Workplane("XY").box(9, 7.5, 3.2).translate((-(M.ESP[0] + 8), M.ESP[1], M.Z_BACK + 1.2 - 1.2 - 1.6))
actors["elektronika"].append((mk(poly(usb), (0.75, 0.75, 0.78)), 0.0, "dol"))

ren = vtk.vtkRenderer(); ren.SetBackground(0.93, 0.94, 0.96)
win = vtk.vtkRenderWindow(); win.SetOffScreenRendering(1); win.AddRenderer(ren); win.SetSize(W, H); win.SetMultiSamples(8)
for g in actors.values():
    for a, _, _ in g:
        ren.AddActor(a)
cam = ren.GetActiveCamera()
cam.SetPosition(900, 560, -700); cam.SetFocalPoint(-60, 170, 250); cam.SetViewUp(0, 1, 0)
cam.SetViewAngle(27)

EXPL = {"rama": 0, "front": 110, "przegrody": 220, "plyta": 360, "elektronika": 480, "pokrywa": 480}
SPLIT = 45      # odsuniecie gornej polowki

def place(dz, split):
    for g, lst in actors.items():
        for a, z, half in lst:
            a.SetPosition(0, split if half == "gora" else 0, z + dz.get(g, 0))
            a.SetVisibility(dz.get(g, 0) < 9000)

def grab():
    ren.ResetCameraClippingRange()
    win.Render()
    f = vtk.vtkWindowToImageFilter(); f.SetInput(win); f.ReadFrontBufferOff(); f.Update()
    img = f.GetOutput(); w, h, _ = img.GetDimensions()
    from vtk.util.numpy_support import vtk_to_numpy
    arr = vtk_to_numpy(img.GetPointData().GetScalars()).reshape(h, w, -1)[::-1]
    return Image.fromarray(arr[:, :, :3].copy())

def to_screen(x, y, z):
    c = vtk.vtkCoordinate(); c.SetCoordinateSystemToWorld(); c.SetValue(x, y, z)
    px, py = c.GetComputedDisplayValue(ren)
    return px, H - py

# ---------- 1) widok rozstrzelony z podpisami ----------
place(EXPL, SPLIT)
img = grab().convert("RGB")
d = ImageDraw.Draw(img)
d.text((40, 30), "Jednorożec A80: kolejność montażu ", font=fnt(34, True), fill=(30, 30, 30))
d.text((40, 76), "Wszystko wkłada się od tyłu w ramę. Górna połówka odsunięta, żeby było widać podział.",
       font=fnt(20), fill=(90, 90, 90))
zc = {"rama": 20, "front": M.Z_FRONT, "przegrody": M.Z_GRID + 12, "plyta": M.Z_LED,
      "elektronika": M.Z_BACK, "pokrywa": M.Z_BACK + 2}
ly = H - 400
for i, (key, label, mat, col) in enumerate(GROUPS):
    z = zc[key] + EXPL[key]
    if key == "elektronika":
        px, py = to_screen(-M.PERF[0], M.PERF[1], z - 3)
        bx, by = px + 40, py + 60
    else:
        px, py = to_screen(0, 262 + SPLIT, z)
        bx, by = px, py - 45
    d.line([(px, py), (bx, by)], fill=(90, 90, 90), width=2)
    d.ellipse([px - 4, py - 4, px + 4, py + 4], fill=(60, 60, 60))
    d.ellipse([bx - 17, by - 17, bx + 17, by + 17], fill=(40, 40, 40))
    d.text((bx, by), str(i + 1), font=fnt(20, True), fill=(255, 255, 255), anchor="mm")
    # legenda
    lx, ly = 40 + (i % 3) * 560, 125 + (i // 3) * 58
    d.rectangle([lx, ly + 2, lx + 24, ly + 26], fill=tuple(int(v * 255) for v in col), outline=(80, 80, 80))
    d.text((lx + 36, ly), label, font=fnt(18, True), fill=(30, 30, 30))
    d.text((lx + 36, ly + 24), mat, font=fnt(16), fill=(90, 90, 90))
img.save(os.path.join(OUT, "montaz_rozstrzelony.png"))
print("zapisano montaz_rozstrzelony.png")

# ---------- 2) GIF ----------
# kamera od tylu z gory: widac, jak kolejne warstwy wsuwaja sie w rame
cam.SetPosition(-445, 505, 610); cam.SetFocalPoint(-15, 135, 40); cam.SetViewAngle(30)
STEPS = [("rama", "Krok 1: sklejenie ramy (góra + dół, 6 kołków ⌀3 mm)"),
         ("front", "Krok 2: front licem do kołnierza ramy"),
         ("przegrody", "Krok 3: kratownica przegród dociska front"),
         ("plyta", "Krok 4: płyta LED z naklejoną taśmą (126 diod)"),
         ("elektronika", "Krok 5: ESP32-S3 i płytka z 74AHCT125N (w kieszeniach pokrywy)"),
         ("pokrywa", "Krok 6: pokrywa tylna, 12 wkrętów M3 x 8")]
ease = lambda t: 0.5 - 0.5 * math.cos(math.pi * t)
frames = []
dz = {k: 9999 for k in EXPL}; dz["rama"] = 0
def frame(caption, split, n=1):
    place(dz, split)
    im = grab().resize((W * 2 // 3, H * 2 // 3), Image.LANCZOS)
    dd = ImageDraw.Draw(im)
    dd.rectangle([0, 0, im.width, 54], fill=(255, 255, 255))
    dd.text((20, 14), caption, font=fnt(22, True), fill=(30, 30, 30))
    for _ in range(n):
        frames.append(im)
# krok 1: polowki ramy
for i in range(18):
    frame(STEPS[0][1], SPLIT * (1 - ease(i / 17)))
frame(STEPS[0][1], 0, 6)
START = 260
for key, cap in STEPS[1:]:
    dz[key] = START
    if key == "elektronika":
        dz["pokrywa"] = 9999
    for i in range(16):
        dz[key] = START * (1 - ease(i / 15))
        if key == "elektronika":
            pass
        frame(cap, 0)
    dz[key] = 0
    frame(cap, 0, 6)
frame("Gotowe: 287 x 270 x 40 mm", 0, 14)
# P mode GIF
pal = [f.convert("P", palette=Image.ADAPTIVE, colors=128) for f in frames]
pal[0].save(os.path.join(OUT, "montaz_animacja.gif"), save_all=True, append_images=pal[1:], duration=70, loop=0, optimize=True)
print("zapisano montaz_animacja.gif", len(frames), "klatek")
