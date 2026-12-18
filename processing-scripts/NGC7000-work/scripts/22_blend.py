#!/usr/bin/env python3
"""Blend: brightness, sky and outer clouds from the natural color picture; color of
the inner nebula (with its blue and green) from the latest version (softcore3).
Run from the work folder, then run finish_natural/NGC7000_blend.ssf."""
import argparse
import numpy as np
from astropy.io import fits
from scipy.ndimage import gaussian_filter as G
from skimage.color import rgb2lab, lab2rgb
from PIL import Image

p = argparse.ArgumentParser()
p.add_argument('--chroma', type=float, default=1.35, help='strength of the latest version color')
p.add_argument('--cool', type=float, default=1.4, help='extra pull where that color is blue')
p.add_argument('--core-dim', type=float, default=0.12, help='lightness taken off the bright center')
p.add_argument('--mix', type=float, default=0.72, help='share of the latest color in the inner nebula')
p.add_argument('--stars', type=float, default=0.80)
p.add_argument('--core-cut', type=float, default=0.0, help='share of brightness taken off the center core at the end')
p.add_argument('--name', default='NGC7000_blend')
p.add_argument('--star-layer', default='proc/stars_nogreen.fit', help='proc/stars_cal.fit = Sun-referenced star colors')
a = p.parse_args()

load = lambda f: fits.getdata(f).astype(np.float32)
def ramp(x, lo, hi):
    t = np.clip((x - lo) / (hi - lo), 0, 1)
    return t * t * (3 - 2 * t)

nat = load('finish_natural/NGC7000_natural_starless.fit')                          # top row first
lat = load('finish_softcore/NGC7000_deeper_red_softcore3_starless.fit')[:, ::-1, :]  # flip to match
stars = load(a.star_layer)
ln, ls = (rgb2lab(x.transpose(1, 2, 0)).astype(np.float32) for x in (nat, lat))
print('orientation check, lightness correlation %.2f' % np.corrcoef(ln[::8, ::8, 0].ravel(), ls[::8, ::8, 0].ravel())[0, 1])

inner = a.mix * ramp(G(ls[..., 0], 25), 22, 36)  # where the latest version has its bright gas
A, B = ls[..., 1] * a.chroma, ls[..., 2] * a.chroma
B = np.where(B < 0, B * a.cool, B)               # bluer
B = np.where(B > 0, B * 0.8, B)               # a little less yellow in the olive
out = ln.copy()
out[..., 0] *= 1 - a.core_dim * ramp(G(ln[..., 0], 40), 50, 68)
out[..., 1] = ln[..., 1] * (1 - inner) + A * inner
out[..., 2] = ln[..., 2] * (1 - inner) + B * inner
neb = np.clip(lab2rgb(out), 0, 1).astype(np.float32).transpose(2, 0, 1)
core = ramp(G(neb.mean(0), 50), 0.48, 0.60)
neb = neb * (1 - a.core_cut * core)
final = 1 - (1 - neb) * (1 - np.clip(stars * a.stars, 0, 1))

root = '/Users/USER/NGC7000-work'
lines = ['requires 1.4.0', 'set32bits', 'setext fit', f'cd {root}/finish_natural']
for tag, img in (('final', final), ('starless', neb)):
    with open(f'finish_natural/{a.name}_{tag}.fit', 'wb') as fh:
        fits.PrimaryHDU(img.astype(np.float32)).writeto(fh)
    dest = f'{root}/results/{a.name}_{tag}'
    lines += [f'load {a.name}_{tag}', 'mirrorx', f'save {dest}', f'savetif {dest}',
              f'savejpg {dest} 95', f'savepng {dest}']
open(f'finish_natural/{a.name}.ssf', 'w').write('\n'.join(lines + ['close']) + '\n')
to8 = lambda x: Image.fromarray((x.transpose(1, 2, 0) * 255 + 0.5).astype(np.uint8))
c = Image.new('RGB', (2724, 900), (255, 255, 255))
for k, x in enumerate((1 - (1 - nat) * (1 - np.clip(stars * 0.95, 0, 1)), final,
                       1 - (1 - lat) * (1 - 0.75 * stars))):
    c.paste(to8(x).resize((900, 900), Image.LANCZOS), (k * 912, 0))
c.save(f'previews/{a.name}_check.jpg', quality=92)
