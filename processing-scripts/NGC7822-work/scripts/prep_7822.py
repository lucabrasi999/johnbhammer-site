"""Remove the sky gradient per channel (polynomial through sigma-clipped low block levels), save linear array."""
import os, numpy as np
from astropy.io import fits
W0 = os.path.expanduser('~/NGC7822-work')
import sys
V = sys.argv[1]
d = fits.getdata(W0 + '/stack_%s.fit' % V).astype(np.float32); _, H, W = d.shape
ny, nx = 18, 32
ORDER = 2
def design(x, y):
    return np.stack([x ** i * y ** j for i in range(ORDER + 1) for j in range(ORDER + 1 - i)], 1)
yy = (np.arange(H) + .5) / H - .5; xx = (np.arange(W) + .5) / W - .5
X, Y = np.meshgrid(xx[::8], yy[::8])
out = np.empty_like(d); bgs = []
for c in range(3):
    S = []
    for j in range(ny):
        for i in range(nx):
            blk = d[c, j * H // ny:(j + 1) * H // ny:3, i * W // nx:(i + 1) * W // nx:3]
            S.append(((i + .5) / nx - .5, (j + .5) / ny - .5, np.percentile(blk, 20)))
    S = np.array(S); A = design(S[:, 0], S[:, 1]); m = np.ones(len(S), bool)
    for it in range(12):
        k = np.linalg.lstsq(A[m], S[m, 2], rcond=None)[0]; r = S[:, 2] - A @ k
        sd = 1.4826 * np.median(np.abs(r[m])); m = (r < 1.0 * sd) & (r > -3 * sd)
    bgfull = sum(k[n] * (xx[None, :] ** i) * (yy[:, None] ** j) for n, (i, j) in enumerate([(i, j) for i in range(ORDER + 1) for j in range(ORDER + 1 - i)]))
    out[c] = d[c] - bgfull.astype(np.float32)
    corner = [float(bgfull[a, b]) for a, b in ((0, 0), (0, -1), (-1, 0), (-1, -1), (H // 2, W // 2))]
    print('ch', c, 'level at center %.5f  corners' % corner[4], np.round(corner[:4], 5), 'resid sd %.6f  used %d/%d' % (sd, m.sum(), len(S)))
os.makedirs(W0 + '/fin_' + V, exist_ok=True)
fits.writeto(W0 + '/fin_%s/comb_ped.fit' % V, (out + 0.002).astype(np.float32), overwrite=True)
print('comb_ped min %.5f max %.4f' % ((out + 0.002).min(), (out + 0.002).max()))
print('saved lin.npy', out.shape, 'sky after: ', [round(float(np.percentile(out[c][::4, ::4], 5)), 6) for c in range(3)])
