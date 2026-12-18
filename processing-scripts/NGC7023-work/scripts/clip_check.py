#!/usr/bin/env python3
"""Look for the flaw found in the M8/M20 picture on 14 Dec 2026: patches where a color
is maxed out (flat, no detail, often hard-edged). Run on every finished picture and
every variation, then still look at the bright cores at 100%.

usage: clip_check.py picture [picture ...]      exit status 1 if any picture fails
needs: numpy, opencv. 8-bit or 16-bit PNG, TIFF or JPEG.
"""
import sys
import numpy as np
import cv2


def patches(mask, level, min_area):
    """Connected areas of mask at least min_area big, with the brightness step at their edge."""
    n, lab, st, cen = cv2.connectedComponentsWithStats(mask.astype(np.uint8))
    out = []
    for k in range(1, n):
        x, y, w, h, area = st[k]
        if area < min_area:
            continue
        box = (slice(max(y - 6, 0), y + h + 6), slice(max(x - 6, 0), x + w + 6))
        inside = (lab[box] == k).astype(np.uint8)
        ring = (cv2.dilate(inside, np.ones((7, 7), np.uint8)) > 0) & (inside == 0)
        step = float(np.median(level[box][inside > 0]) - np.median(level[box][ring])) if ring.any() else 0.0
        out.append((int(area), int(cen[k, 0]), int(cen[k, 1]), step))
    return sorted(out, reverse=True)


def check(path):
    a = cv2.imread(path, cv2.IMREAD_UNCHANGED)
    if a is None:
        sys.exit("cannot read " + path)
    if a.ndim == 2:
        a = cv2.cvtColor(a, cv2.COLOR_GRAY2BGR)
    x = a[..., :3].astype(np.float32) * (255.0 / (65535 if a.dtype == np.uint16 else 255))
    min_area = max(30, int(x.shape[0] * x.shape[1] * 2.5e-6))
    low = x.min(axis=2)
    found = []
    for i, name in ((2, "red"), (1, "green"), (0, "blue")):
        c = x[..., i]
        # one color at the top while the pixel is far from white (stars are near white)
        found += [(name + " maxed out", *p) for p in patches((c >= 253) & (c - low > 60), c, min_area)]
    # white blow-out: all three at the top over an area much larger than a star core
    found += [("white blow-out", *p) for p in patches(low >= 253, low, min_area * 40)]
    print(("FAIL " if found else "pass ") + path)
    for what, area, cx, cy, step in found[:8]:
        edge = ", HARD EDGE" if step > 20 else ""
        print(f"     {what}: {area} px around x={cx} y={cy}, step at edge {step:.0f} levels{edge}")
    return not found


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    results = [check(p) for p in sys.argv[1:]]
    sys.exit(0 if all(results) else 1)
