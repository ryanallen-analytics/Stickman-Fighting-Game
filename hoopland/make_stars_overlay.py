"""Generate the LA Stars court overlay for Hoop Land (1024x512 transparent PNG).

A sleek floor: a big faint Walk of Fame star stained behind the logo, a
minimal fictional sponsor ("Palisade Arena") on either side of half court
clear of the three-point arcs, and a hashtag on the near apron.
Sized for the logo at 200%.
"""
from court_template import COURT
from PIL import Image, ImageDraw, ImageFont
import math, os

W, H = 1024, 512
LW, LH = W // 2, H // 2  # pixel-art layer, upscaled 2x
STAIN = (164, 116, 74)
PURPLE = (85, 37, 130)
GOLD = (253, 185, 39)
GOLD_DARK = (190, 130, 20)
HERE = os.path.dirname(os.path.abspath(__file__))
LEFT, TOP, RIGHT, BOTTOM = (v // 2 for v in COURT)   # court edges on the 2x pixel grid
CX, CY = (LEFT + RIGHT) // 2, (TOP + BOTTOM) // 2
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS_LIGHT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

def star_points(r, inner=0.45):
    pts = []
    for k in range(10):
        rr = r if k % 2 == 0 else r * inner
        a = math.radians(-90 + k * 36)
        pts.append((CX + rr * math.cos(a), CY + rr * math.sin(a)))
    return pts

# ---------- big faint Walk of Fame star behind the logo ----------
star = Image.new("RGBA", (LW, LH), (0, 0, 0, 0))
sd = ImageDraw.Draw(star)
sd.polygon(star_points(62), fill=STAIN + (80,))
sd.polygon(star_points(54), outline=STAIN + (130,))       # the inset border of a Walk of Fame star
img = star.resize((W, H), Image.NEAREST)
d = ImageDraw.Draw(img)

# ---------- Palisade Arena: minimal fictional arena sponsor ----------
word_font, sub_font = ImageFont.truetype(SANS, 14), ImageFont.truetype(SANS_LIGHT, 10)

def spaced(x, y, text, font, fill, spacing):
    for ch in text:
        d.text((x, y), ch, font=font, fill=fill)
        x += d.textlength(ch, font=font) + spacing

def width(text, font, spacing):
    return sum(d.textlength(ch, font=font) for ch in text) + spacing * (len(text) - 1)

def palm(x, cy):
    """A minimal palm: a curved trunk and six drooping fronds."""
    d.line([(x - 1, cy + 10), (x, cy + 4), (x + 2, cy - 1), (x + 4, cy - 5)], fill=GOLD_DARK + (255,), width=2)
    top = (x + 4, cy - 5)
    for ang, length in ((-175, 9), (-140, 8), (-105, 6), (-70, 6), (-35, 8), (0, 9)):
        a = math.radians(ang)
        mid = (top[0] + length * 0.6 * math.cos(a), top[1] + length * 0.6 * math.sin(a))
        end = (top[0] + length * math.cos(a), top[1] + length * math.sin(a) + 3)     # tips droop
        d.line([top, mid, end], fill=GOLD_DARK + (255,), width=2)
    d.ellipse([top[0] - 1, top[1] - 1, top[0] + 2, top[1] + 2], fill=PURPLE + (255,))   # coconuts

def sponsor(cx, cy):
    """Draw the sponsor centered on (cx, cy) and return its bounding box."""
    word_w = width("PALISADE", word_font, 2)
    total = 20 + word_w
    x = cx - total / 2
    palm(x + 5, cy - 2)
    spaced(x + 20, cy - 10, "PALISADE", word_font, PURPLE + (255,), 2)
    sub_w = width("ARENA", sub_font, 5)
    spaced(x + total - sub_w, cy + 8, "ARENA", sub_font, GOLD_DARK + (255,), 5)
    return (x - 2, cy - 12, x + total + 2, cy + 21)

boxes = [sponsor(426, 132), sponsor(1024 - 426, 132)]

# ---------- hashtag on the near apron ----------
d.text(((COURT[0] + COURT[2]) / 2, COURT[3] + 30), "#STARPOWER", font=ImageFont.truetype(SANS, 16), fill=PURPLE + (255,), anchor="mm")

img.save(os.path.join(HERE, "la-stars-overlay.png"))
print("saved; sponsor boxes:", [tuple(round(v) for v in b) for b in boxes])
