import os, numpy as np, warnings
from astropy.io import fits
from astropy.wcs import WCS
from scipy.spatial import cKDTree
warnings.filterwarnings('ignore')
W0 = os.path.expanduser('~/NGC7023-work')
oct_ = fits.getdata(W0 + '/stack_oct.fit').astype(np.float32)
_, H, W = oct_.shape
wo = WCS(fits.Header.fromstring(open(W0 + '/wcs_oct.hdr').read()))
g = np.genfromtxt(W0 + '/gaia/field.csv', delimiter=',', skip_header=1)
x, y = wo.all_world2pix(g[:, 0], g[:, 1], 0)
ok = (x > 40) & (x < W - 40) & (y > 40) & (y < H - 40)
g, x, y = g[ok], x[ok], y[ok]
tree = cKDTree(np.c_[x, y])
iso = np.array([len(tree.query_ball_point([x[i], y[i]], 26)) == 1 for i in range(len(x))])
sel = iso & (g[:, 2] > 10.3) & (g[:, 2] < 13.8)
g, x, y = g[sel], x[sel], y[sel]
print('isolated Gaia stars', len(g))
R = 40
gy_, gx_ = np.mgrid[-R:R + 1, -R:R + 1]; rr0 = np.hypot(gx_, gy_)
def phot(img, mask=None):
    rows = []
    for xi, yi, G, c in zip(x, y, g[:, 2], g[:, 3]):
        ix, iy = int(round(xi)), int(round(yi))
        if mask is not None and not mask[iy - 12:iy + 13, ix - 12:ix + 13].all(): rows.append(None); continue
        cut = img[:, iy - R:iy + R + 1, ix - R:ix + R + 1]
        s = cut[1] - np.median(cut[1])
        p = np.clip(s, 0, None) * (rr0 < 6)
        if p.sum() <= 0: rows.append(None); continue
        cx, cy = (p * gx_).sum() / p.sum(), (p * gy_).sum() / p.sum()
        r2 = np.hypot(gx_ - cx, gy_ - cy)
        ap = r2 < 9; an = (r2 > 14) & (r2 < 24)
        bg = np.median(cut[:, an], axis=1)
        f = (cut[:, ap] - bg[:, None]).sum(1)
        if cut[:, r2 < 5].max() > 0.17 or (f <= 0).any(): rows.append(None); continue
        rows.append(f)
    return rows
fo = phot(oct_)
res = {}
for name in ('A18', 'A19'):
    a = np.load(W0 + '/%s_on_oct.npy' % name); m = np.load(W0 + '/%s_mask.npy' % name)
    fa = phot(a, m)
    idx = [i for i in range(len(fo)) if fo[i] is not None and fa[i] is not None]
    O = np.array([fo[i] for i in idx]); A = np.array([fa[i] for i in idx]); col = g[idx, 3]; mag = g[idx, 2]
    print(name, 'stars', len(idx))
    w = np.ones(len(idx))
    for it in range(8):
        M = np.zeros((3, 3)); rms = np.zeros(3)
        for c in range(3):
            Wt = w / (O[:, c] + 1e-9)  # roughly relative-error weighting
            sol = np.linalg.lstsq(O * np.sqrt(Wt)[:, None], A[:, c] * np.sqrt(Wt), rcond=None)[0]
            M[c] = sol
        pred = O @ M.T
        rel = (A - pred) / (np.abs(A) + 1e-9)
        sd = 1.4826 * np.median(np.abs(rel - np.median(rel, axis=0)), axis=0)
        w = ((np.abs(rel) < 3 * sd).all(1)).astype(float)
    print(' M (Aug_rgb = M * Oct_rgb):\n', M.round(4))
    print(' relative scatter per channel (robust)', sd.round(4), 'kept', int(w.sum()))
    # trend of residual with BP-RP colour
    for c, nm in enumerate('RGB'):
        k = w > 0
        pf = np.polyfit(col[k] - 0.82, rel[k, c], 1)
        print('  resid vs colour slope %s: %.4f per mag' % (nm, pf[0]))
    res[name] = M
    np.save(W0 + '/M_%s.npy' % name, M)
    # simple per-channel ratio (stars at G2V colour) for reference
    k = w > 0
    print(' median A/O ratio per channel', np.median(A[k] / O[k], axis=0).round(4))
