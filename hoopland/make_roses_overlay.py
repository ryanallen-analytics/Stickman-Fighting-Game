"""Generate the Portland Roses court overlay for Hoop Land (1024x512 transparent PNG).

A minimal floor: a faint stained Mount Hood rising behind the logo, the
St. Johns Bridge stained along the near sideline, a minimal fictional
sponsor ("Fernhollow Center") on either side of half court clear of the
three-point arcs, and a hashtag on the near apron.
"""
from court_template import COURT
from PIL import Image, ImageDraw, ImageFont
import math, os

W, H = 1024, 512
LW, LH = W // 2, H // 2  # pixel-art layer, upscaled 2x
STAIN = (140, 84, 44)
SNOW = (246, 222, 190)
RED = (206, 32, 46)
BLACK = (20, 18, 22)
GRAY = (104, 96, 96)
WHITE = (255, 255, 255)
HERE = os.path.dirname(os.path.abspath(__file__))
LEFT, TOP, RIGHT, BOTTOM = (v // 2 for v in COURT)   # court edges on the 2x pixel grid
CX = (LEFT + RIGHT) // 2
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS_LIGHT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

# ---------- faint Mount Hood behind the logo ----------
PEAK, FOOT = (CX, 76), 170
LEFT_RIDGE = [(CX - 10, 92), (CX - 18, 104), (CX - 30, 124), (CX - 44, 146), (CX - 58, FOOT)]
RIGHT_RIDGE = [(CX + 8, 90), (CX + 20, 112), (CX + 34, 134), (CX + 48, 154), (CX + 58, FOOT)]
mountain = Image.new("RGBA", (LW, LH), (0, 0, 0, 0))
md = ImageDraw.Draw(mountain)
md.polygon([PEAK] + RIGHT_RIDGE + LEFT_RIDGE[::-1], fill=STAIN + (255,))
md.polygon([PEAK] + RIGHT_RIDGE + [(CX + 6, FOOT)], fill=(110, 62, 30, 255))          # shadowed east face
md.polygon([PEAK, (CX - 10, 92), (CX - 14, 100), (CX - 8, 97), (CX - 3, 106), (CX + 2, 98), (CX + 8, 104),
            (CX + 12, 98), (CX + 8, 90)], fill=SNOW + (255,))                         # snowcap with a ragged edge
fade = Image.new("L", (LW, LH), 0)
fd = ImageDraw.Draw(fade)
for y in range(PEAK[1], FOOT + 1):                        # strong at the summit, gone at the foot
    fd.line([(0, y), (LW, y)], fill=round(100 * (1 - (y - PEAK[1]) / (FOOT - PEAK[1])) ** 0.7 + 12))
mountain.putalpha(Image.composite(fade, Image.new("L", (LW, LH), 0), mountain.getchannel("A")))

# ---------- St. Johns Bridge stained along the near sideline ----------
bridge = Image.new("L", (LW, LH), 0)
b = ImageDraw.Draw(bridge)
DECK = BOTTOM - 8
b.rectangle([186, DECK, 326, DECK + 1], fill=255)
for tx in (226, 286):                                     # Gothic towers with pointed tops
    b.rectangle([tx - 3, DECK - 26, tx + 3, BOTTOM], fill=255)
    b.polygon([(tx - 3, DECK - 26), (tx, DECK - 33), (tx + 3, DECK - 26)], fill=255)
    b.rectangle([tx - 1, DECK - 20, tx + 1, DECK - 10], fill=0)                        # the arched openings
def sag(x0, y0, x1, y1, depth):
    return [(x0 + (x1 - x0) * t / 40, y0 + (y1 - y0) * t / 40 + depth * math.sin(math.pi * t / 40)) for t in range(41)]
for pts in (sag(226, DECK - 30, 286, DECK - 30, 24), sag(186, DECK - 2, 226, DECK - 30, -6), sag(286, DECK - 30, 326, DECK - 2, -6)):
    b.line(pts, fill=255)
for hx in range(232, 282, 6):                             # hangers from the main cable to the deck
    t = (hx - 226) / 60
    b.line([(hx, DECK - 30 + 24 * math.sin(math.pi * t)), (hx, DECK)], fill=255)
for px in (200, 312):
    b.rectangle([px - 1, DECK + 2, px + 1, BOTTOM], fill=255)
bridge_layer = Image.new("RGBA", (LW, LH), (0, 0, 0, 0))
bridge_layer.paste(STAIN + (110,), (0, 0), bridge)
mountain.alpha_composite(bridge_layer)
img = mountain.resize((W, H), Image.NEAREST)
d = ImageDraw.Draw(img)

# ---------- Fernhollow Center: minimal fictional arena sponsor ----------
word_font, sub_font = ImageFont.truetype(SANS, 13), ImageFont.truetype(SANS_LIGHT, 10)

def spaced(x, y, text, font, fill, spacing):
    for ch in text:
        d.text((x, y), ch, font=font, fill=fill)
        x += d.textlength(ch, font=font) + spacing

def width(text, font, spacing):
    return sum(d.textlength(ch, font=font) for ch in text) + spacing * (len(text) - 1)

def fern(x, cy):
    """A minimal fern frond: a curved stem with leaflets shrinking toward the tip."""
    d.line([(x, cy + 8), (x + 2, cy - 2), (x + 6, cy - 9)], fill=BLACK + (255,), width=2)
    for k, (fx, fy) in enumerate(((x + 1, cy + 5), (x + 2, cy + 1), (x + 3, cy - 3), (x + 5, cy - 7))):
        length = 6 - k
        d.line([(fx, fy), (fx - length, fy - 2)], fill=RED + (255,), width=2)
        d.line([(fx, fy), (fx + length, fy - 3)], fill=RED + (255,), width=2)

def sponsor(cx, cy):
    """Draw the sponsor centered on (cx, cy) and return its bounding box."""
    word_w = width("FERNHOLLOW", word_font, 1)
    total = 18 + word_w
    x = cx - total / 2
    fern(x + 6, cy - 2)
    spaced(x + 18, cy - 10, "FERNHOLLOW", word_font, BLACK + (255,), 1)
    sub_w = width("CENTER", sub_font, 5)
    spaced(x + total - sub_w, cy + 8, "CENTER", sub_font, GRAY + (255,), 5)
    return (x - 2, cy - 12, x + total + 2, cy + 21)

boxes = [sponsor(432, 132), sponsor(1024 - 432, 132)]

# ---------- hashtag on the near apron ----------
d.text(((COURT[0] + COURT[2]) / 2, COURT[3] + 30), "#INFULLBLOOM", font=ImageFont.truetype(SANS, 16), fill=WHITE + (255,), anchor="mm")

img.save(os.path.join(HERE, "portland-roses-overlay.png"))
print("saved; sponsor boxes:", [tuple(round(v) for v in b) for b in boxes])
