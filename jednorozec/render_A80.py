"""Renders of the unicorn A80 model (VTK, offscreen)."""
import os, sys
import vtk
import cadquery as cq
import jednorozec_A80_model as M

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))
COL = {"W": (255, 246, 250), "S": (214, 196, 240), "s": (176, 156, 222), "h": (255, 214, 90),
       "H": (255, 170, 40), "E": (40, 30, 90), "N": (255, 140, 180), "F": (170, 140, 220),
       "f": (120, 95, 185), "R": (255, 70, 90), "O": (255, 150, 50), "Y": (255, 225, 60),
       "G": (90, 220, 120), "B": (70, 160, 255), "V": (170, 90, 255)}

parts = M.build()


def actor(shape, color, opacity=1.0, emissive=False):
    pd = shape.val().toVtkPolyData(0.05, 0.2) if hasattr(shape, "val") else shape
    n = vtk.vtkPolyDataNormals(); n.SetInputData(pd); n.SetFeatureAngle(30); n.Update()
    m = vtk.vtkPolyDataMapper(); m.SetInputConnection(n.GetOutputPort()); m.ScalarVisibilityOff()
    a = vtk.vtkActor(); a.SetMapper(m)
    p = a.GetProperty(); p.SetColor(*color); p.SetOpacity(opacity)
    if emissive:
        p.SetAmbient(1.0); p.SetDiffuse(0.0); p.SetSpecular(0.0)
    else:
        p.SetAmbient(0.25); p.SetDiffuse(0.8); p.SetSpecular(0.1)
    return a


def scene(actors, cam_pos, focal, up, fname, bg=(0.91, 0.92, 0.94), size=(1600, 1400), scale=None, lights=True):
    r = vtk.vtkRenderer(); r.SetBackground(*bg)
    for a in actors:
        r.AddActor(a)
    w = vtk.vtkRenderWindow(); w.SetOffScreenRendering(1); w.AddRenderer(r); w.SetSize(*size)
    w.SetMultiSamples(8)
    c = r.GetActiveCamera(); c.SetPosition(*cam_pos); c.SetFocalPoint(*focal); c.SetViewUp(*up)
    if scale:
        c.ParallelProjectionOn(); c.SetParallelScale(scale)
    else:
        r.ResetCamera(); c.Zoom(1.15)
    if not lights:
        r.RemoveAllLights()
        l = vtk.vtkLight(); l.SetLightTypeToHeadlight(); l.SetIntensity(0.25); r.AddLight(l)
    w.Render()
    f = vtk.vtkWindowToImageFilter(); f.SetInput(w); f.Update()
    wr = vtk.vtkPNGWriter(); wr.SetFileName(os.path.join(OUT, fname)); wr.SetInputConnection(f.GetOutputPort()); wr.Write()
    print("saved", fname)


def placed(dz=None, dy_half=0.0):
    acts = []
    for name, (kind, wp, z) in parts.items():
        zz = z + (dz[kind] if dz else 0)
        dy = dy_half if name.startswith("gora") else 0
        acts.append(actor(wp.translate((0, dy, zz)), M.COLORS[kind]))
    return acts


# lamp coordinates: front at z = 0 (facing -z), y up. Front camera: position z < 0.
cx, cy = 0, 125
# 1) front, daytime (off)
scene(placed(), (-260, cy + 120, -620), (cx, cy, 20), (0, 1, 0), "render_A80_przod.png")

# 2) night: pixels in the drawing colours
acts = []
for name, (kind, wp, z) in parts.items():
    if kind in ("front",):
        continue
    if kind == "linie":
        acts.append(actor(wp.translate((0, 0, z - 0.05)), (0.02, 0.02, 0.02)))
        continue
    acts.append(actor(wp.translate((0, 0, z)), tuple(v * 0.25 for v in M.COLORS[kind])))
for r_, c_ in M.CELLS:
    ch = M.ART[r_][c_]
    col = tuple(v / 255 for v in COL[ch])
    t = cq.Workplane("XY").box(M.P, M.P, 0.4).translate((-(M.gx(c_) + M.P / 2), M.ry(r_) + M.P / 2, M.Z_FRONT + 0.25))
    acts.append(actor(t, col, emissive=True))
scene(acts, (0, cy, -900), (0, cy, 0), (0, 1, 0), "render_A80_noc.png", bg=(0.06, 0.06, 0.08), scale=150, lights=False)

# 3) exploded view from the back (side), top moved away from the bottom
dz = {"rama": 0, "front": -70, "linie": -70, "przegrody": 60, "plyta": 140, "pokrywa": 230}
scene(placed(dz, 60), (650, cy + 350, 700), (0, cy + 30, 80), (0, 1, 0), "render_A80_rozstrzelony.png")

# 4) from the back without the cover: electronics, LED plate, TTP223 pocket
acts = []
for name, (kind, wp, z) in parts.items():
    if kind == "pokrywa":
        continue
    acts.append(actor(wp.translate((0, 0, z)), M.COLORS[kind]))
for name, (kind, wp, z) in parts.items():
    if kind == "pokrywa":
        # cover turned with its inner side to the camera (ribs, electronics pockets)
        acts.append(actor(wp.rotate((0, 0, 0), (0, 1, 0), 180).translate((-300, 0, 40)), M.COLORS[kind]))
scene(acts, (-150, cy - 250, 800), (-150, cy, 20), (0, 1, 0), "render_A80_tyl.png", size=(2000, 1100))
