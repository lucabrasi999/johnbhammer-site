#!/usr/bin/env python3
"""Tone down the brown clouds around the lower half of the center in softcore2.
Run after 19_softcore2.py and its .ssf, from the work folder, then run
finish_softcore/NGC7000_deeper_red_softcore3.ssf.
Where the gas is brown (red and green above blue) in the lower half, light above
the sky level is lowered: red 38%, green 35%, blue 20%. Pink and lavender gas
(blue at or above green), the upper half and the stars are not changed."""
import numpy as np
from astropy.io import fits
from scipy.ndimage import gaussian_filter as G

CUT = np.array([0.38, 0.35, 0.20], np.float32)[:, None, None]
FLOOR = np.array([36, 34, 34], np.float32)[:, None, None] / 255     # about the dark sky level
load = lambda f: fits.getdata(f).astype(np.float32)[:, ::-1, :]     # top row first

def ramp(x, a, b):                       # smooth 0 to 1 between a and b
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)

old = load('results/NGC7000_deeper_red_softcore2_starless.fit')
stars = fits.getdata('proc/stars_nogreen.fit').astype(np.float32)   # already top row first
screen = lambda neb: 1 - (1 - neb) * (1 - 0.75 * stars)
print('rebuild of previous version, max diff %.1e' %
      np.abs(screen(old) - load('results/NGC7000_deeper_red_softcore2_final.fit')).max())

sm = np.stack([G(c, 8) for c in old]) * 255
r, g, b = sm
lum = 0.299 * r + 0.587 * g + 0.114 * b
brown = ramp(r - b, 4, 12) * ramp(g - b, -3, 3)
rows = ((np.arange(old.shape[1], dtype=np.float32) - 162) / 2581)[:, None]   # height in the August framing
w = G((ramp(rows, 0.48, 0.62) * brown).astype(np.float32), 12)
w *= ramp(g - b, -5, 0) * (1 - ramp(lum, 100, 125))                 # pink, lavender and bright gas kept
new = old - CUT * w * np.clip(old - FLOOR, 0, None)
final = screen(new)

root = '/Users/USER/NGC7000-work'
name = 'NGC7000_deeper_red_softcore3'
lines = ['requires 1.4.0', 'set32bits', 'setext fit', f'cd {root}/finish_softcore']
for tag, img in (('final', final), ('starless', new)):
    with open(f'finish_softcore/{name}_{tag}.fit', 'wb') as fh:
        fits.PrimaryHDU(img[:, ::-1, :].astype(np.float32)).writeto(fh)
    dest = f'{root}/results/{name}_{tag}'
    lines += [f'load {name}_{tag}', f'save {dest}', f'savetif {dest}']
    if tag == 'final':
        lines += [f'savejpg {dest} 95', f'savepng {dest}']
open(f'finish_softcore/{name}.ssf', 'w').write('\n'.join(lines + ['close']) + '\n')

sel = (w > 0.8) & (lum > 48)
a_, b_ = (np.array([np.median(i[c][sel]) for c in range(3)]) * 255 for i in (old, new))
print('brown clouds: before', a_.round(), 'after', b_.round(), 'change %', ((b_ / a_ - 1) * 100).round())
top = np.broadcast_to(rows < 0.45, lum.shape); pink = (b - g > 6) & (lum > 80)
for label, m in (('upper half', top), ('pink and lavender', pink)):
    print(label, 'largest change (0-255): %.2f' % (np.abs(new - old).max(0)[m].max() * 255))
