import os, json
from PIL import Image, ImageDraw
import jednorozec as J
res = json.load(open('dane.json'))
segs = J.version_A80()
res['A80'] = J.render('A80', segs, ["A80"], ["Siatka 16 x 15, tasma w pionowych kolumnach"], False)
json.dump(res, open('dane.json', 'w'), indent=1, ensure_ascii=False)
# comparison at the same scale, aligned to the bottom
LB = (232, 234, 238)
ims = []
for tag, segs in (('A', J.version_A()), ('A80', J.version_A80())):
    cv = J.Canvas(segs)
    ims.append((tag, cv, J.lamp(cv, 'day', LB), J.lamp(cv, 'night', (14, 15, 20))))
m = 60
W = sum(i[2].width for i in ims) + 3 * m
H = max(i[2].height for i in ims)
out = Image.new('RGB', (W, 2 * H + 260), LB)
d = ImageDraw.Draw(out)
d.text((m, 30), "Jednorozec: A (20 x 19) i A80 (16 x 15), ta sama skala", font=J.font(40, True), fill=(30, 30, 30))
x = m
for tag, cv, day, night in ims:
    w, h = J.dims(cv)
    n = sum(len(s.pix) for s in cv.segs)
    out.paste(day, (x, 130 + H - day.height))
    nb = Image.new('RGB', (day.width, H), (14, 15, 20)); nb.paste(night, (0, H - night.height))
    out.paste(nb, (x, 150 + H))
    d.text((x, 2 * H + 170), f"{tag}: {w:.0f} x {h:.0f} x 40 mm, {n} LEDs, {n/60:.1f} m of strip",
           font=J.font(28, True), fill=(30, 30, 30))
    x += day.width + m
out.save('porownanie_A_A80.png')
print(json.dumps(res['A80'], ensure_ascii=False))
