"""English copies of the three assembly pictures used in the tutorial (saved to docs/tutorial/img/en/).

Only the Polish captions are painted over and rewritten; the drawings themselves are untouched.
Run: python docs/tutorial/relabel_en.py      (needs pillow and the DejaVu Sans font)
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent.parent
OUT = Path(__file__).resolve().parent / "img" / "en"
INK, MUTED = (30, 30, 30), (90, 90, 90)


def font(size, bold=False):
    return ImageFont.truetype("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf", size)


def exploded(src, dst, title, sub, step, items):
    im = Image.open(ROOT / src).convert("RGB")
    d = ImageDraw.Draw(im)
    bg = im.getpixel((4, 4))
    d.rectangle((0, 0, im.width, 118), fill=bg)
    d.text((40, 30), title, font=font(34, True), fill=INK)
    d.text((40, 76), sub, font=font(20), fill=MUTED)
    for i, (label, mat) in enumerate(items):
        x, y = 76 + (i % 3) * step, 126 + (i // 3) * 58
        d.rectangle((x - 2, y - 3, x + step - 45, y + 44), fill=bg)
        d.text((x, y), label, font=font(18, True), fill=INK)
        d.text((x, y + 24), mat, font=font(16), fill=MUTED)
    im.save(OUT / dst, optimize=True)


def placement():
    im = Image.open(ROOT / "electronics_extras/placement_INMP441_TTP223.png").convert("RGB")
    d = ImageDraw.Draw(im)
    # (box to clear, text, size, anchor point, anchor, colour)
    for box, text, size, xy, a, col in (
        ((180, 115, 850, 148), "Unicorn A80 (front view, electronics on the bottom cover)", 20, (515, 132), "mm", INK),
        ((1130, 20, 1735, 52), "Creeper (front view, electronics on the body cover)", 20, (1433, 36), "mm", INK),
        ((1850, 215, 2500, 270), "Cross-section of the microphone pocket\n(same idea as the TTP223 pocket)", 20, (2174, 242), "mm", INK),
        ((335, 1026, 460, 1064), "INMP441\n⌀1.5 hole, facing down", 15, (338, 1045), "lm", INK),
        ((640, 1022, 745, 1048), "5 V power", 15, (648, 1034), "lm", INK),
        ((1462, 1094, 1565, 1120), "5 V power", 15, (1469, 1107), "lm", INK),
        ((806, 704, 960, 744), "TTP223\n(touch through 1.4 mm)", 15, (809, 725), "lm", INK),
        ((1611, 641, 1764, 681), "TTP223\n(touch through 1.4 mm)", 15, (1614, 662), "lm", INK),
        ((1143, 634, 1268, 675), "INMP441\n⌀1.5 side hole", 15, (1146, 655), "lm", INK),
        ((367, 778, 470, 796), "(40×30 board)", 12, (418, 787), "mm", INK),
        ((1325, 743, 1420, 761), "(40×30 board)", 12, (1373, 752), "mm", INK),
        ((2150, 298, 2415, 322), "back cover 3 mm (wall side)", 14, (2282, 310), "mm", INK),
        ((2169, 384, 2445, 406), "INMP441 board, hole towards the wall", 14, (2173, 395), "lm", INK),
        ((2169, 414, 2445, 436), "0.8 mm foam ring (seal)", 14, (2173, 425), "lm", INK),
        ((2240, 472, 2325, 492), "LED plate", 14, (2282, 482), "mm", INK),
        ((1905, 448, 1964, 471), "sound", 14, (1962, 460), "rm", (229, 57, 53)),
        ((1950, 583, 2042, 622), "frame wall\n5 mm", 14, (2038, 602), "rm", INK),
        ((2141, 568, 2400, 622), "pocket 14.5 × 14.5 × 3.6 mm,\n1.4 mm of wall left, ⌀1.5 hole\n+ ⌀3 chamfer outside", 14, (2146, 595), "lm", INK),
        ((2210, 655, 2355, 678), "dividers 24 mm", 15, (2282, 666), "mm", (120, 120, 120)),
        ((2220, 888, 2345, 912), "flange / front", 14, (2282, 900), "mm", INK),
    ):
        d.rectangle(box, fill=im.getpixel(box[:2]))
        d.text(xy, text, font=font(size), fill=col, anchor=a, align="right" if a[0] == "r" else "center" if a[0] == "m" else "left")
    im.save(OUT / "10_electronics_placement.png", optimize=True)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    white = "white PETG"
    exploded("creeper/model/assembly_exploded.png", "08_assembly_creeper.png", "Creeper: assembly order",
             "Everything goes into the frame from the back. Head moved away to show the split.", 480,
             [("1. Frame (head + body, 4 pins ⌀3)", "green PETG"), ("2. Front with pixel grid", "natural PETG + black PETG"),
              ("3. Divider grid 24 mm", white), ("4. LED plate + WS2812B strip", white),
              ("5. ESP32-S3 + 74AHCT125N", "electronics"), ("6. Back cover (10 × M3)", "green PETG")])
    exploded("unicorn/model_A80/assembly_exploded.png", "09_assembly_unicorn.png", "Unicorn A80: assembly order",
             "Everything goes into the frame from the back. Top half moved away to show the split.", 560,
             [("1. Frame (top + bottom, 6 pins ⌀3)", "PETG Sakura Pink"), ("2. Front with pixel grid", "natural PETG + PETG-CF"),
              ("3. Divider grid 24 mm", white), ("4. LED plate + WS2812B strip", white),
              ("5. ESP32-S3 + 74AHCT125N", "electronics"), ("6. Back cover (12 × M3)", "PETG Sakura Pink")])
    placement()
