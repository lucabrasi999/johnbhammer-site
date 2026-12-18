#!/usr/bin/env python3
"""Tone down the dim brown clouds in the lower half of the natural color picture.
Run after natural_color.py, from the work folder, then run finish_natural/NGC7000_natural_v2.ssf.
Red is lowered most (25%), then green (21%), then blue (17%), only where the gas is dim.
Bright gas, dark sky and stars are not changed."""
import numpy as np
from astropy.io import fits
from scipy.ndimage import gaussian_filter as G

CUT = np.array([0.25, 0.21, 0.17], np.float32)[:, None, None]
FLOOR = np.array([0.050, 0.043, 0.046], np.float32)[:, None, None]   # sky floor of natural_color.py
load = lambda f: fits.getdata(f).astype(np.float32)                   # row 0 = top here

def ramp(x, a, b):                       # smooth 0 to 1 between a and b
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)

old = load('finish_natural/NGC7000_natural_starless.fit')
stars = np.clip(load('proc/stars_nogreen.fit') * 0.95, 0, 1)
check = np.abs(1 - (1 - old) * (1 - stars) - load('finish_natural/NGC7000_natural_final.fit')).max()
print('rebuild of previous version, max diff %.1e' % check)

H = old.shape[1]
lum = G(0.299 * old[0] + 0.587 * old[1] + 0.114 * old[2], 8) * 255
rows = np.arange(H, dtype=np.float32)[:, None] / H
w = G((ramp(rows, 0.45, 0.62) * ramp(lum, 22, 40)).astype(np.float32), 10) * (1 - ramp(lum, 80, 125))   # bright gas kept
new = old - CUT * w * np.clip(old - FLOOR, 0, None)
final = 1 - (1 - new) * (1 - stars)

root = '/Users/USER/NGC7000-work'
lines = ['requires 1.4.0', 'set32bits', 'setext fit', f'cd {root}/finish_natural']
for tag, img in (('final', final), ('starless', new)):
    with open(f'finish_natural/NGC7000_natural_v2_{tag}.fit', 'wb') as fh:
        fits.PrimaryHDU(img.astype(np.float32)).writeto(fh)
    dest = f'{root}/results/NGC7000_natural_v2_{tag}'
    lines += [f'load NGC7000_natural_v2_{tag}', 'mirrorx', f'save {dest}', f'savetif {dest}',
              f'savejpg {dest} 95', f'savepng {dest}']
open('finish_natural/NGC7000_natural_v2.ssf', 'w').write('\n'.join(lines + ['close']) + '\n')

sel = (w > 0.8) & (lum > 45) & (lum < 80)
a, b = (np.array([np.median(i[c][sel]) for c in range(3)]) * 255 for i in (old, new))
print('brown clouds: before', a.round(), 'after', b.round(), 'change %', ((b / a - 1) * 100).round())
for label, m in (('bright gas', lum > 130), ('upper half', np.broadcast_to(rows < 0.40, lum.shape))):
    print(label, 'largest change (0-255): %.2f' % (np.abs(new - old).max(0)[m].max() * 255))
