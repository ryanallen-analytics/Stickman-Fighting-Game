"""Recover a team's pixel-art logo from a Hoop Land court screenshot.

Used when a logo's original link has died: Hoop Land draws the logo
pixel-perfect at center court, so this finds its pixel grid, samples one
color per cell, clears the floor around it, and saves a square PNG.

Usage: python3 recover_logo.py CROP.png OUT.png MIN_PX MAX_PX [all-floor]
  CROP.png  the logo cut out of a screenshot with some floor around it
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

def edges(axis):
    """Positions where the color changes along an axis, pooled over many lines."""
    diff = np.abs(np.diff(a, axis=axis)).sum(axis=2) > 30
    return np.nonzero(diff)[1 - axis] + 1 if axis == 1 else np.nonzero(diff)[0] + 1

def fit_grid(pos, lo, hi):
    """Pixel size and offset whose grid lines sit closest to the observed color edges."""
    best = None
    for s in np.arange(lo, hi, 0.005):
        for off in np.arange(0, s, 0.25):
            r = (pos - off) % s
            score = np.minimum(r, s - r).mean()
            if best is None or score < best[0]:
                best = (score, s, off)
    return best[1], best[2]

lo, hi = float(sys.argv[3]), float(sys.argv[4])
sx, ox = fit_grid(edges(1), lo, hi)
sy, oy = fit_grid(edges(0), lo, hi)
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
