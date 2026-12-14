"""Recover a team's pixel-art logo from a Hoop Land court screenshot.

Used when a logo's original link has died: Hoop Land draws logos
pixel-perfect, at center court and on the arrow buttons of other teams'
screens, so this finds the logo's pixel grid, samples one color per cell,
clears the background around it, and saves a square PNG.

Usage: python3 recover_logo.py CROP.png OUT.png MIN_PX MAX_PX [all-floor]
  CROP.png  the logo cut out of a screenshot with some background around it
  MIN_PX/MAX_PX  range to search for the on-screen size of one logo pixel
  all-floor  also clear floor-colored pixels trapped inside the logo
             (only for logos that use no floor colors themselves)
"""
import sys
from collections import deque
import numpy as np
from PIL import Image

crop_path, out_path = sys.argv[1:3]
a = np.array(Image.open(crop_path).convert("RGB")).astype(int)
H, W, _ = a.shape

def fit_axis(lines, lo, hi):
    """Pixel size and offset along one axis that best redraw the image from one sample per cell.

    `lines` holds rows (or columns) of the image as (n, length, 3). For each candidate grid, every
    screen pixel is predicted by the color at the center of its cell; the right grid predicts the
    image almost exactly, while a wrong one smears colors across cell borders.
    """
    length = lines.shape[1]
    x = np.arange(length)
    best = None
    for s in np.arange(lo, hi, 0.005):
        for off in np.arange(0, s, 0.25):
            cell = np.floor((x - off) / s)
            center = np.clip(np.round(off + (cell + 0.5) * s - 0.5).astype(int), 0, length - 1)
            err = np.abs(lines - lines[:, center]).sum(axis=2).mean()
            if best is None or err < best[0]:
                best = (err, s, off)
    return best[1], best[2]

lo, hi = float(sys.argv[3]), float(sys.argv[4])
sx, ox = fit_axis(a[::3], lo, hi)                        # sample every third row
sy, oy = fit_axis(a[:, ::3].transpose(1, 0, 2), lo, hi)  # and every third column
print(f"grid: {sx:.3f} x {sy:.3f} px, offset {ox:.2f}, {oy:.2f}")
cols = int((W - ox) // sx)
rows = int((H - oy) // sy)
small = np.zeros((rows, cols, 3), int)
for r in range(rows):
    for c in range(cols):
        y, x = int(oy + (r + 0.5) * sy), int(ox + (c + 0.5) * sx)
        small[r, c] = a[min(y, H - 1), min(x, W - 1)]

# floor colors: everything along the crop's border, minus the dark half-court line
border = np.concatenate([small[0], small[-1], small[:, 0], small[:, -1]])
floor = [p for p in border if p.sum() > 150]
def is_floor(p):
    return min(np.abs(np.array(floor) - p).sum(axis=1)) < 40

alpha = np.full((rows, cols), 255)
seen = np.zeros((rows, cols), bool)
q = deque((r, c) for r in range(rows) for c in range(cols) if r in (0, rows - 1) or c in (0, cols - 1))
while q:
    r, c = q.popleft()
    if seen[r, c]:
        continue
    seen[r, c] = True
    if not is_floor(small[r, c]):
        continue
    alpha[r, c] = 0
    for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        nr, nc = r + dr, c + dc
        if 0 <= nr < rows and 0 <= nc < cols and not seen[nr, nc]:
            q.append((nr, nc))

if len(sys.argv) > 5 and sys.argv[5] == "all-floor":     # logo has no floor colors: clear trapped pockets too
    for r in range(rows):
        for c in range(cols):
            if is_floor(small[r, c]):
                alpha[r, c] = 0

# drop the half-court line: dark one-cell-wide strands with clear space on both sides
changed = True
while changed:
    changed = False
    for r in range(rows):
        for c in range(cols):
            if alpha[r, c] and small[r, c].sum() < 150:
                left = c == 0 or alpha[r, c - 1] == 0
                right = c == cols - 1 or alpha[r, c + 1] == 0
                end = r in (0, rows - 1) or alpha[r - 1, c] == 0 or alpha[r + 1, c] == 0
                if left and right and end:
                    alpha[r, c] = 0
                    changed = True

ys, xs = np.nonzero(alpha)
small, alpha = small[ys.min():ys.max() + 1, xs.min():xs.max() + 1], alpha[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
rgba = np.dstack([small, alpha]).astype(np.uint8)
side = max(rgba.shape[:2])
canvas = Image.new("RGBA", (side, side), (0, 0, 0, 0))                 # square, centered, like the team logos
canvas.paste(Image.fromarray(rgba, "RGBA"), ((side - rgba.shape[1]) // 2, (side - rgba.shape[0]) // 2))
scale = max(1, 320 // side)
canvas.resize((side * scale, side * scale), Image.NEAREST).save(out_path)
print(f"logo grid {rgba.shape[1]}x{rgba.shape[0]} cells -> saved {side * scale}px square")
