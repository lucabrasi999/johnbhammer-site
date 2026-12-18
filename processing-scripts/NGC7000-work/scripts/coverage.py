# largest rectangle covered by every stacked frame and by the UV/IR stack
import numpy as np, os
from scipy import ndimage as ndi
from astropy.io import fits
def valid(p):
    d = np.asarray(fits.getdata(p))[::4, ::4]
    return ~ndi.binary_opening(d <= 0, np.ones((3, 3)))
cov = None
for b in ['Ha', 'SII', 'OIII_HaF', 'OIII_SIIF']:
    fs = sorted(x for x in os.listdir('all/sel_' + b) if x.endswith('.fit'))
    for f in fs[::6] + fs[-1:]:
        real = 'all/' + os.path.basename(os.readlink(f'all/sel_{b}/{f}'))
        m = valid(real); cov = m if cov is None else cov & m
    print(b, 'cum coverage %.3f' % cov.mean())
for c in 'RGB':
    cov &= valid(f'align/uv{c}_al.fit')
print('with uvir %.3f' % cov.mean())
H, W = cov.shape; h = np.zeros(W, int); best = (0, 0, 0, 0, 0)
for y in range(H):
    h = np.where(cov[y], h + 1, 0); stk = []
    for x in range(W + 1):
        cur = h[x] if x < W else 0; start = x
        while stk and stk[-1][1] >= cur:
            s, hh = stk.pop()
            if hh * (x - s) > best[0]: best = (hh * (x - s), s, y - hh + 1, x - s, hh)
            start = s
        stk.append((start, cur))
_, x, y, w, hh = best
print('array rect x', x*4+8, 'y', y*4+8, 'w', w*4-16, 'h', hh*4-16, 'full', H*4, W*4)
for b in ['Ha','SII','OIII_all']:
    d = fits.getdata(f'results/{b}_stack.fit'); hd = fits.getheader(f'results/{b}_stack.fit')
    print(b, hd.get('STACKCNT'), hd.get('LIVETIME'), 'median %.6f max %.4f' % (np.median(d), d.max()), hd.get('ROWORDER'))
