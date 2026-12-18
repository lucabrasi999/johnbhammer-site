#!/usr/bin/env python3
"""Cross-check of the star color balance: measure Sun-like stars (Gaia BP-RP near 0.82) in the linear
UV/IR data. The gains that make their red and blue equal to their green should agree with Siril's SPCC."""
import numpy as np
from astropy.io import fits
from astropy.wcs import WCS
from scipy import ndimage
h = fits.open('spcc/uv_wcs.fit')[0]
d = h.data.astype(np.float64); w = WCS(h.header, naxis=2)
C, H, W = d.shape
ra, dec, g, bprp = np.loadtxt('spcc/gaia_colors.csv', delimiter=',', skiprows=1, unpack=True)
x, y = w.all_world2pix(ra, dec, 0)
yy, xx = np.mgrid[-14:15, -14:15]; rr = np.hypot(xx, yy)
ap, an = rr <= 4.5, (rr >= 8) & (rr <= 14)
rows = []
for xi, yi, gm, c in zip(x, y, g, bprp):
    ix, iy = int(round(xi)), int(round(yi))
    if not (15 <= ix < W-15 and 15 <= iy < H-15): continue
    cut = d[:, iy-14:iy+15, ix-14:ix+15]
    if cut[:, ap].max() > 0.7: continue
    bg = np.median(cut[:, an], axis=1)
    f = (cut[:, ap] - bg[:, None]).sum(1)
    if (f <= 0).any(): continue
    rows.append((c, gm, f[0]/f[1], f[2]/f[1]))
rows = np.array(rows)
print('stars measured', len(rows))
sun = rows[(rows[:, 0] > 0.72) & (rows[:, 0] < 0.92)]
rg, bg_ = np.median(sun[:, 2]), np.median(sun[:, 3])
se = lambda v: 1.253*v.std()/np.sqrt(len(v))
print('Sun-like stars', len(sun), 'R/G %.3f (+-%.3f) B/G %.3f (+-%.3f)' % (rg, se(sun[:, 2]), bg_, se(sun[:, 3])))
print('gains relative to green that make them neutral: R %.3f  B %.3f' % (1/rg, 1/bg_))
for lo, hi in [(-0.3, 0.3), (0.72, 0.92), (1.5, 2.5)]:
    s = rows[(rows[:, 0] > lo) & (rows[:, 0] < hi)]
    print('BP-RP %4.1f..%4.1f  n=%4d  R/G %.3f  B/G %.3f' % (lo, hi, len(s), np.median(s[:, 2]), np.median(s[:, 3])))
np.save('spcc/star_phot.npy', rows)
