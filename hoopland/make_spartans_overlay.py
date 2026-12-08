"""Generate the Milwaukee Spartans court overlay for Hoop Land (1024x512 transparent PNG).

The Spartan-and-lakefront theme as quiet silhouettes: a tone-on-tone Greek
key band on the far apron, a single-tone laurel wreath stained around the
logo, and the Milwaukee lakefront stained along the near sideline.
"""
from court_template import COURT
from PIL import Image, ImageDraw
import math, os

W, H = 1024, 512
LW, LH = W // 2, H // 2  # pixel-art layer, upscaled 2x
STAIN = (118, 66, 30)
APRON_TONE = (4, 40, 16)                              # just darker than the green apron
HERE = os.path.dirname(os.path.abspath(__file__))
LEFT, TOP, RIGHT, BOTTOM = (v // 2 for v in COURT)   # court edges on the 2x pixel grid
CX, CY = (LEFT + RIGHT) // 2, (TOP + BOTTOM) // 2
SCORER = (234, 278)                                   # scorer's table gap on the far apron

img = Image.new("RGBA", (LW, LH), (0, 0, 0, 0))
d = ImageDraw.Draw(img)

# ---------- tone-on-tone Greek key along the far apron ----------
KEY = (
    "#######.",
    "#.....#.",
    "#.###.#.",
    "#.#.#.#.",
    "#.#...#.",
    "#.#####.",
    "#.......",
    "########",
)
BAND_TOP = TOP - 12
for x0, x1 in ((LEFT + 4, SCORER[0] - 4), (SCORER[1] + 4, RIGHT - 4)):
    units = (x1 - x0) // 8
    for u in range(units):
        for r, row in enumerate(KEY):
            for c, ch in enumerate(row):
                if ch == "#":
                    d.point((x0 + u * 8 + c, BAND_TOP + r), fill=APRON_TONE + (200,))

# ---------- single-tone laurel wreath around the logo ----------
wreath = Image.new("L", (LW, LH), 0)
w = ImageDraw.Draw(wreath)
R = 40
def leaf(x, y, ang):
    a = math.radians(ang)
    tip = (x + 7 * math.cos(a), y + 7 * math.sin(a))
    nx, ny = math.cos(a + math.pi / 2) * 2.5, math.sin(a + math.pi / 2) * 2.5
    mid = (x + 3.5 * math.cos(a), y + 3.5 * math.sin(a))
    w.polygon([(x, y), (mid[0] + nx, mid[1] + ny), tip, (mid[0] - nx, mid[1] - ny)], fill=255)
for sgn in (-1, 1):                                       # left and right branches, bottom to top
    degs = [t if sgn < 0 else 180 - t for t in range(98, 250, 3)]
    w.line([(CX + R * math.cos(math.radians(g)), CY + R * math.sin(math.radians(g))) for g in degs], fill=255, width=2)
    for t in range(106, 246, 14):                         # fewer leaves than before, for a calmer wreath
        deg = t if sgn < 0 else 180 - t
        a = math.radians(deg)
        x, y = CX + R * math.cos(a), CY + R * math.sin(a)
        grow = deg + 90 if sgn < 0 else deg - 90
        leaf(x, y, grow - 38)
        leaf(x, y, grow + 38)

# ---------- Milwaukee lakefront silhouette along the near sideline ----------
BASE = BOTTOM
sky = Image.new("L", (LW, LH), 0)
m = ImageDraw.Draw(sky)
# Hoan Bridge: tied arch over the deck
DECK = BASE - 6
m.rectangle([184, DECK, 210, DECK + 1], fill=255)
m.arc([188, DECK - 14, 206, DECK + 14], 180, 360, fill=255, width=2)
for hx in range(191, 205, 3):
    top = DECK - math.sqrt(max(0, 81 - (hx - 197) ** 2)) * 14 / 9
    m.line([(hx, top + 1), (hx, DECK)], fill=255)
for px in (188, 205):
    m.rectangle([px, DECK + 2, px + 1, BASE], fill=255)
# City Hall: tall tower with a pointed spire
m.rectangle([212, BASE - 10, 228, BASE], fill=255)
m.rectangle([216, BASE - 22, 224, BASE], fill=255)
m.polygon([(216, BASE - 22), (220, BASE - 31), (224, BASE - 22)], fill=255)
for x0, x1, h in ((232, 244, 30), (262, 270, 22), (272, 278, 14)):
    m.rectangle([x0, BASE - h, x1, BASE], fill=255)
m.rectangle([248, BASE - 26, 258, BASE], fill=255)                  # Northwestern Mutual Tower
m.pieslice([248, BASE - 30, 258, BASE - 22], 180, 360, fill=255)
# Milwaukee Art Museum: pavilion, spread wings and leaning mast
m.rectangle([282, BASE - 6, 328, BASE - 2], fill=255)
MX = 305
for sgn in (-1, 1):
    fan = [(MX, BASE - 7)]
    for k in range(10):
        a = math.radians(-90 + sgn * (26 + k * 6.5))
        fan.append((MX + 22 * math.cos(a), BASE - 7 + 16 * math.sin(a)))
    m.polygon(fan, fill=255)
m.line([(MX, BASE - 3), (MX + 10, BASE - 30)], fill=255, width=2)
m.line([(182, BASE), (330, BASE)], fill=255)

stain = Image.new("RGBA", (LW, LH), (0, 0, 0, 0))
stain.paste(STAIN + (85,), (0, 0), wreath)
stain.paste(STAIN + (95,), (0, 0), sky)
img.alpha_composite(stain)

img.resize((W, H), Image.NEAREST).save(os.path.join(HERE, "milwaukee-spartans-overlay.png"))
print("saved")
