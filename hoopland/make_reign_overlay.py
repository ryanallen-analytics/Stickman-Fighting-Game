"""Generate the Kansas City Reign court overlay for Hoop Land (1024x512 transparent PNG).

A sleek floor: a faint stained Kansas City skyline along the near sideline,
a minimal fictional sponsor ("Cascada Center", for the City of Fountains)
on either side of half court clear of the three-point arcs, and a hashtag
on the near apron.
"""
from court_template import COURT
from PIL import Image, ImageDraw, ImageFont
import math, os

W, H = 1024, 512
LW, LH = W // 2, H // 2  # pixel-art layer, upscaled 2x
STAIN = (120, 66, 30)
NAVY = (20, 36, 86)
MAROON = (122, 31, 43)
WATER = (70, 130, 200)
WHITE = (255, 255, 255)
HERE = os.path.dirname(os.path.abspath(__file__))
LEFT, TOP, RIGHT, BOTTOM = (v // 2 for v in COURT)   # court edges on the 2x pixel grid
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS_LIGHT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

# ---------- faint Kansas City skyline stained along the near sideline ----------
BASE = BOTTOM
sky = Image.new("L", (LW, LH), 0)
m = ImageDraw.Draw(sky)
# Liberty Memorial: a slender tower with a flame on top, over its broad base
m.rectangle([190, BASE - 6, 216, BASE], fill=255)
m.rectangle([200, BASE - 38, 206, BASE], fill=255)
m.polygon([(200, BASE - 38), (203, BASE - 44), (206, BASE - 38)], fill=255)
# Kauffman Center: stacked curved shells
for k, (x0, h) in enumerate(((218, 16), (224, 20), (230, 14))):
    m.pieslice([x0, BASE - h, x0 + 16, BASE + h], 180, 270, fill=255)
m.rectangle([218, BASE - 4, 242, BASE], fill=255)
# downtown towers
m.polygon([(246, BASE), (246, BASE - 30), (256, BASE - 36), (256, BASE)], fill=255)        # One Kansas City Place
m.rectangle([258, BASE - 28, 266, BASE], fill=255)                                         # Town Pavilion
m.polygon([(258, BASE - 28), (262, BASE - 33), (266, BASE - 28)], fill=255)
m.rectangle([268, BASE - 24, 274, BASE], fill=255)                                         # 909 Walnut
m.line([(271, BASE - 30), (271, BASE - 24)], fill=255)
for x0, x1, h in ((276, 284, 16), (285, 292, 11)):
    m.rectangle([x0, BASE - h, x1, BASE], fill=255)
# Bartle Hall: a long low hall with tall pylons crowned by sculptures
m.rectangle([294, BASE - 7, 330, BASE], fill=255)
for px in (298, 308, 318, 328):
    m.rectangle([px - 1, BASE - 26, px, BASE - 7], fill=255)
    m.ellipse([px - 3, BASE - 30, px + 2, BASE - 26], fill=255)
layer = Image.new("RGBA", (LW, LH), (0, 0, 0, 0))
layer.paste(STAIN + (95,), (0, 0), sky)
img = layer.resize((W, H), Image.NEAREST)
d = ImageDraw.Draw(img)

# ---------- Cascada Center: minimal fictional arena sponsor ----------
word_font, sub_font = ImageFont.truetype(SANS, 14), ImageFont.truetype(SANS_LIGHT, 10)

def spaced(x, y, text, font, fill, spacing):
    for ch in text:
        d.text((x, y), ch, font=font, fill=fill)
        x += d.textlength(ch, font=font) + spacing

def width(text, font, spacing):
    return sum(d.textlength(ch, font=font) for ch in text) + spacing * (len(text) - 1)

def fountain(x, cy):
    """A minimal fountain: three arcs of water rising from a basin."""
    d.rectangle([x, cy + 5, x + 14, cy + 7], fill=NAVY + (255,))
    d.rectangle([x + 6, cy - 1, x + 8, cy + 5], fill=NAVY + (255,))
    d.arc([x + 1, cy - 8, x + 13, cy + 6], 180, 360, fill=WATER + (255,), width=2)
    d.line([(x + 7, cy - 9), (x + 7, cy - 2)], fill=WATER + (255,), width=2)

def sponsor(cx, cy):
    """Draw the sponsor centered on (cx, cy) and return its bounding box."""
    word_w = width("CASCADA", word_font, 3)
    total = 20 + word_w
    x = cx - total / 2
    fountain(x, cy - 2)
    spaced(x + 20, cy - 10, "CASCADA", word_font, NAVY + (255,), 3)
    sub_w = width("CENTER", sub_font, 5)
    spaced(x + total - sub_w, cy + 8, "CENTER", sub_font, MAROON + (255,), 5)
    return (x - 2, cy - 12, x + total + 2, cy + 21)

boxes = [sponsor(432, 132), sponsor(1024 - 432, 132)]

# ---------- hashtag on the near apron ----------
d.text(((COURT[0] + COURT[2]) / 2, COURT[3] + 30), "#LONGLIVETHEREIGN", font=ImageFont.truetype(SANS, 16), fill=WHITE + (255,), anchor="mm")

img.save(os.path.join(HERE, "kansas-city-reign-overlay.png"))
print("saved; sponsor boxes:", [tuple(round(v) for v in b) for b in boxes])
