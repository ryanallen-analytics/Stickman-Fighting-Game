"""Generate the Brooklyn Ballers court overlay for Hoop Land (1024x512 transparent PNG).

A sleek floor: the Brooklyn Bridge stained faintly along the near sideline,
a minimal fictional sponsor ("Kingswell Center") on either side of half
court clear of the three-point arcs, and a hashtag on the near apron.
"""
from court_template import COURT
from PIL import Image, ImageDraw, ImageFont
import math, os

W, H = 1024, 512
LW, LH = W // 2, H // 2  # pixel-art layer, upscaled 2x
STAIN = (64, 64, 72)
BLACK = (16, 16, 20)
GRAY = (96, 96, 104)
WHITE = (255, 255, 255)
HERE = os.path.dirname(os.path.abspath(__file__))
LEFT, TOP, RIGHT, BOTTOM = (v // 2 for v in COURT)   # court edges on the 2x pixel grid
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS_LIGHT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

# ---------- Brooklyn Bridge stained along the near sideline ----------
bridge = Image.new("L", (LW, LH), 0)
b = ImageDraw.Draw(bridge)
DECK = BOTTOM - 7
TOWERS = (222, 290)
TOWER_TOP = DECK - 32
b.rectangle([182, DECK, 330, DECK + 2], fill=255)
for tx in TOWERS:                                         # stone towers with twin pointed Gothic arches
    b.rectangle([tx - 7, TOWER_TOP, tx + 7, BOTTOM], fill=255)
    b.rectangle([tx - 8, TOWER_TOP - 2, tx + 8, TOWER_TOP], fill=255)   # cornice
    for ax in (tx - 4, tx + 2):
        b.rectangle([ax, TOWER_TOP + 10, ax + 2, DECK - 1], fill=0)
        b.polygon([(ax, TOWER_TOP + 10), (ax + 1, TOWER_TOP + 6), (ax + 2, TOWER_TOP + 10)], fill=0)

def sag(x0, y0, x1, y1, depth, n=40):
    return [(x0 + (x1 - x0) * t / n, y0 + (y1 - y0) * t / n + depth * math.sin(math.pi * t / n)) for t in range(n + 1)]

MAIN = sag(TOWERS[0], TOWER_TOP + 1, TOWERS[1], TOWER_TOP + 1, 26)
SIDE_L = sag(184, DECK - 1, TOWERS[0], TOWER_TOP + 1, -5)
SIDE_R = sag(TOWERS[1], TOWER_TOP + 1, 328, DECK - 1, -5)
for cable in (MAIN, SIDE_L, SIDE_R):
    b.line(cable, fill=255)
for x, y in MAIN[3:-3:3]:                                 # vertical suspenders
    b.line([(x, y), (x, DECK)], fill=255)
for tx in TOWERS:                                         # the diagonal stays that give the bridge its web
    for k in range(1, 5):
        b.line([(tx, TOWER_TOP + 2), (tx - k * 7, DECK)], fill=255)
        b.line([(tx, TOWER_TOP + 2), (tx + k * 7, DECK)], fill=255)
layer = Image.new("RGBA", (LW, LH), (0, 0, 0, 0))
layer.paste(STAIN + (80,), (0, 0), bridge)
img = layer.resize((W, H), Image.NEAREST)
d = ImageDraw.Draw(img)

# ---------- Kingswell Center: minimal fictional arena sponsor ----------
word_font, sub_font = ImageFont.truetype(SANS, 14), ImageFont.truetype(SANS_LIGHT, 10)

def spaced(x, y, text, font, fill, spacing):
    for ch in text:
        d.text((x, y), ch, font=font, fill=fill)
        x += d.textlength(ch, font=font) + spacing

def width(text, font, spacing):
    return sum(d.textlength(ch, font=font) for ch in text) + spacing * (len(text) - 1)

def crown(x, cy):
    """A minimal three-point crown on a band."""
    d.polygon([(x, cy + 4), (x, cy - 5), (x + 4, cy - 1), (x + 7, cy - 7), (x + 10, cy - 1), (x + 14, cy - 5), (x + 14, cy + 4)],
              fill=BLACK + (255,))
    d.rectangle([x, cy + 6, x + 14, cy + 7], fill=BLACK + (255,))

def sponsor(cx, cy):
    """Draw the sponsor centered on (cx, cy) and return its bounding box."""
    word_w = width("KINGSWELL", word_font, 2)
    total = 20 + word_w
    x = cx - total / 2
    crown(x, cy - 2)
    spaced(x + 20, cy - 10, "KINGSWELL", word_font, BLACK + (255,), 2)
    sub_w = width("CENTER", sub_font, 5)
    spaced(x + total - sub_w, cy + 8, "CENTER", sub_font, GRAY + (255,), 5)
    return (x - 2, cy - 12, x + total + 2, cy + 21)

boxes = [sponsor(432, 132), sponsor(1024 - 432, 132)]

# ---------- hashtag on the near apron ----------
d.text(((COURT[0] + COURT[2]) / 2, COURT[3] + 30), "#BROOKLYNMADE", font=ImageFont.truetype(SANS, 16), fill=WHITE + (255,), anchor="mm")

img.save(os.path.join(HERE, "brooklyn-ballers-overlay.png"))
print("saved; sponsor boxes:", [tuple(round(v) for v in b) for b in boxes])
