#!/usr/bin/env python3
"""Natural color rendering: hues matched to unfiltered/stock DSLR photos, structure
and detail from the deep narrowband stacks, stars from the UV/IR frames.
Run from the work folder. Writes finish_natural/<name>.fit and .ssf, then run the
.ssf with siril-cli."""
import argparse
import numpy as np
from astropy.io import fits
from scipy.ndimage import gaussian_filter as G
from PIL import Image

p = argparse.ArgumentParser()
p.add_argument('--name', default='NGC7000_natural')
p.add_argument('--midtones', type=float, default=0.24, help='higher = darker')
p.add_argument('--peak', type=float, default=0.64, help='brightest nebula luminance')
p.add_argument('--oiii', type=float, default=1.15, help='more = stronger lavender/rose contrast')
p.add_argument('--pink', type=float, default=0.64, help='blue share of the Ha color')
p.add_argument('--dust', type=float, default=0.17, help='warm glow from UV/IR frames')
p.add_argument('--stars', type=float, default=0.95)
p.add_argument('--siril-root', default='/Users/USER/NGC7000-work')
a = p.parse_args()

def load(f):
    d = fits.getdata(f).astype(np.float32)
    return d / 65535 if d.max() > 2 else d

# sky levels measured on a dark patch (same values as the other versions)
h, s, o = (load(f'gx/{n}_dn.fits') - k for n, k in
           (('Ha', .0011016), ('SII', .0014765), ('OIII_all', .0027353)))
pos = lambda x: np.clip(x, 0, None)

# brightness: all three lines in camera units
E = pos(h) + pos(s) + 0.6 * pos(o)
x = np.clip(E / np.percentile(E, 99.7), 0, 1)
m = a.midtones
Y = a.peak * (m - 1) * x / ((2 * m - 1) * x - m)

# hue: smoothed ratios so faint areas do not get color noise
hs, ss, os_ = (pos(G(v, 6)) for v in (h, s, o))
eps = 3e-5
# oxygen share, with the contrast raised: rose ridges, lavender center
ratio = os_ / (hs + eps)
f_o = np.clip(0.24 + a.oiii * (ratio - 0.42), 0.06, 0.45)
f_s = ss / (hs + ss + eps)
f_s = np.clip((f_s - 0.15) / 0.5, 0, 1)          # only clearly SII-rich gas
bright = np.clip(G(Y, 6) / 0.35, 0, 1)
f_o = 0.10 * (1 - bright) + f_o * bright

def col(rgb):
    return np.array(rgb, np.float32)[:, None, None]

c_ha = col((1.0, 0.52, 0.46)) * (1 - bright) + col((1.0, 0.49, a.pink)) * bright
c_red = c_ha * (1 - f_s) + col((1.0, 0.34, 0.38)) * f_s
C = c_red * (1 - f_o) + col((0.55, 0.86, 1.0)) * f_o
luma = 0.299 * C[0] + 0.587 * C[1] + 0.114 * C[2]
neb = np.clip(C / luma * Y, 0, 1)

# sky floor plus warm dust/starlight glow, smooth, from the UV/IR starless frame
uv = load('proc/uv_gx_starless.fit').mean(0)
uv = G(uv, 10)
lo, hi = np.percentile(uv, [2, 98])
cont = np.clip((uv - lo) / (hi - lo), 0, 1)
sky = col((0.050, 0.043, 0.046)) + a.dust * cont * col((1.0, 0.76, 0.58))

stars = np.clip(load('proc/stars_nogreen.fit') * a.stars, 0, 1)
starless = 1 - (1 - sky) * (1 - neb)
final = 1 - (1 - starless) * (1 - stars)

root = a.siril_root
lines = ['requires 1.4.0', 'set32bits', 'setext fit', f'cd {root}/finish_natural']
for tag, img in (('final', final), ('starless', starless)):
    with open(f'finish_natural/{a.name}_{tag}.fit', 'wb') as fh:   # overwrite in place
        fits.PrimaryHDU(img.astype(np.float32)).writeto(fh)
    dest = f'{root}/results/{a.name}_{tag}'
    lines += [f'load {a.name}_{tag}', 'mirrorx', f'save {dest}', f'savetif {dest}',
              f'savejpg {dest} 95', f'savepng {dest}']
    im = Image.fromarray((final if tag == 'final' else starless).clip(0, 1).transpose(1, 2, 0)
                         .__mul__(255).__add__(0.5).astype(np.uint8))
    if tag == 'final':      # row 0 on top = same orientation as the mirrored outputs
        im.resize((1400, 1400), Image.LANCZOS).save(f'previews/{a.name}_preview.jpg', quality=92)
open(f'finish_natural/{a.name}.ssf', 'w').write('\n'.join(lines + ['close']) + '\n')
for n, q in (('bright10', 90), ('median', 45)):
    lum = 0.299 * final[0] + 0.587 * final[1] + 0.114 * final[2]
    sm = np.stack([G(c, 12) for c in starless])
    ls = sm.mean(0)
    sel = (ls >= np.percentile(ls, q)) & (ls <= np.percentile(ls, q + 10))
    v = [float(np.median(c[sel]) * 255) for c in sm]
    print(n, 'RGB %.0f %.0f %.0f' % tuple(v), 'G/R %.2f B/R %.2f' % (v[1] / v[0], v[2] / v[0]))
