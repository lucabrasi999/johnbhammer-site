#!/usr/bin/env python3
"""From NGC7000_deeper_red_green5_blue20_dim10: center core another 10% dimmer
(all colors equally) and less red outside the core (red only; green and blue
untouched). Stars unchanged. Run from the work folder, then run the .ssf."""
import numpy as np
from astropy.io import fits
from scipy.ndimage import gaussian_filter as G
from PIL import Image

CORE_DIM, RED_CUT = 0.10, 0.58     # RED_CUT: share of red's excess over green/blue removed
name = 'NGC7000_deeper_red_softcore2'
load = lambda f: fits.getdata(f).astype(np.float32)

base = load('results/NGC7000_deeper_red_green5_blue20_dim10_starless.fit')
stars = load('proc/stars_nogreen.fit')[:, ::-1, :]      # match the mirrored results
wW = G(load('finish_NGC7000_deeper_red_no_green/wW.fit')[::-1], 4)

t = np.clip((G(base.mean(0), 50) - 0.35) / 0.12, 0, 1)
core = t * t * (3 - 2 * t)                              # smooth edge

neb = base * (1 - CORE_DIM * core)
excess = np.clip(neb[0] - np.maximum(neb[1], neb[2]), 0, None)
neb[0] -= RED_CUT * excess * (1 - core) * wW
final = 1 - (1 - neb) * (1 - 0.75 * stars)

root = '/Users/USER/NGC7000-work'
lines = ['requires 1.4.0', 'set32bits', 'setext fit', f'cd {root}/finish_softcore']
for tag, img in (('final', final), ('starless', neb)):
    with open(f'finish_softcore/{name}_{tag}.fit', 'wb') as fh:
        fits.PrimaryHDU(img.astype(np.float32)).writeto(fh)
    dest = f'{root}/results/{name}_{tag}'
    lines += [f'load {name}_{tag}', f'save {dest}', f'savetif {dest}']
    if tag == 'final':
        lines += [f'savejpg {dest} 95', f'savepng {dest}']
open(f'finish_softcore/{name}.ssf', 'w').write('\n'.join(lines + ['close']) + '\n')

sky = wW < 0.01
for label, sel in (('core', core > 0.95), ('outer red', (core < 0.05) & (wW > 0.99) & (excess > 0.08)), ('sky', sky)):
    a = np.array([np.median(base[i][sel]) for i in range(3)]) * 255
    b = np.array([np.median(neb[i][sel]) for i in range(3)]) * 255
    print(f'{label}: before {a.round()} after {b.round()} change % {((b / a - 1) * 100).round(1)}')
print('largest green/blue change outside the core:',
      float(np.abs(neb[1:] - base[1:])[:, core == 0].max()))
