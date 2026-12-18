import sys, os, numpy as np, warnings
from scipy import ndimage
from scipy.spatial import cKDTree
from astropy.io import fits
from astropy.coordinates import SkyCoord
import astropy.units as u
from astropy.wcs.utils import fit_wcs_from_points
warnings.filterwarnings('ignore')
src, ra0d, dec0d, out = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
W0 = os.path.expanduser('~/NGC7023-work')
d = fits.getdata(src).astype(np.float32)
img = d[1] + d[2] * 0.5 + d[0] * 0.5
H, W = img.shape
# keep array order as stored (x = column, y = row); the WCS is fitted to that pixel grid
hp = img - ndimage.median_filter(img[::2, ::2], 9).repeat(2, 0).repeat(2, 1)[:H, :W]
sm = ndimage.gaussian_filter(hp, 1.5)
noise = 1.4826 * np.median(np.abs(sm - np.median(sm)))
peaks = (sm == ndimage.maximum_filter(sm, 13)) & (sm > 15 * noise)
yy, xx = np.nonzero(peaks)
stars = []
gy, gx = np.mgrid[-5:6, -5:6]
for y, x in zip(yy, xx):
    if y < 8 or x < 8 or y >= H - 8 or x >= W - 8: continue
    c = np.clip(hp[y - 5:y + 6, x - 5:x + 6], 0, None); s = c.sum()
    if s <= 0: continue
    stars.append((x + (c * gx).sum() / s, y + (c * gy).sum() / s, s))
stars = np.array(stars)
big = ndimage.uniform_filter(np.clip(img - np.median(img[::4, ::4]), 0, None), 31)
stars[:, 2] = big[np.round(stars[:, 1]).astype(int), np.round(stars[:, 0]).astype(int)]
stars = stars[np.argsort(-stars[:, 2])]
print('image stars', len(stars))
g = np.genfromtxt(W0 + '/gaia/field.csv', delimiter=',', skip_header=1)
g = g[np.argsort(g[:, 2])]          # brightest first
ra, dec = g[:, 0], g[:, 1]
ra0, dec0 = np.radians(ra0d), np.radians(dec0d)
r, dd = np.radians(ra), np.radians(dec)
den = np.sin(dec0) * np.sin(dd) + np.cos(dec0) * np.cos(dd) * np.cos(r - ra0)
xi = np.cos(dd) * np.sin(r - ra0) / den
eta = (np.cos(dec0) * np.sin(dd) - np.sin(dec0) * np.cos(dd) * np.cos(r - ra0)) / den
cen = np.array([W / 2, H / 2])
sc = 206265 * 3.72e-3 / 360; cat = np.c_[xi, eta] * 206265 / sc
S = stars[:, :2]; keep = []
for i in range(len(S)):
    if all(np.hypot(*(S[i] - S[j])) > 40 for j in keep): keep.append(i)
    if len(keep) >= 1500: break
S = S[keep]; stars = stars[keep]
full = cKDTree(S)
Sz = S[:40] - cen
C = cat[:90]
ii, ij = np.triu_indices(len(Sz), 1); ci, cj = np.triu_indices(len(C), 1)
ci, cj = np.r_[ci, cj], np.r_[cj, ci]
dS = Sz[ij] - Sz[ii]; lS = np.hypot(*dS.T)
best = (0,)
for par in (1, -1):
    Cp = C * [par, 1]; dC = Cp[cj] - Cp[ci]; lC = np.hypot(*dC.T)
    o = np.argsort(lC); lCs = lC[o]
    for k in range(len(ii)):
        if lS[k] < 500: continue
        lo, hi = np.searchsorted(lCs, [lS[k] * 0.98, lS[k] * 1.02])
        if hi <= lo: continue
        m = o[lo:hi]
        scale = lS[k] / lC[m]
        th = np.arctan2(dS[k, 1], dS[k, 0]) - np.arctan2(dC[m, 1], dC[m, 0])
        c, s_ = np.cos(th), np.sin(th)
        R = np.stack([np.stack([c, -s_], 1), np.stack([s_, c], 1)], 1) * scale[:, None, None]
        t = Sz[ii[k]] - np.einsum('nij,nj->ni', R, Cp[ci[m]])
        pred = np.einsum('nij,kj->nki', R, Cp[:60]) + t[:, None, :] + cen
        dist, _ = full.query(pred.reshape(-1, 2), distance_upper_bound=25)
        n = np.isfinite(dist).reshape(len(m), -1).sum(1)
        j = int(n.argmax())
        if n[j] > best[0]: best = (int(n[j]), par, R[j], t[j])
n, par, R, t0 = best
print('pair match inliers', n, 'parity', par, 'scale', np.sqrt(np.linalg.det(R)).round(4), 'angle', np.degrees(np.arctan2(R[1, 0], R[0, 0])).round(2), 'offset', t0.round())
pred = (cat * [par, 1]) @ R.T + t0 + cen
tree = cKDTree(stars[:, :2])
def design(p, order):
    q = (p - cen) / 3000
    return np.stack([q[:, 0] ** i * q[:, 1] ** (n_ - i) for n_ in range(order + 1) for i in range(n_ + 1)], 1)
p = pred.copy()
for tol, order in [(40, 1), (25, 1), (12, 2), (8, 3), (5, 3), (3, 3), (3, 3)]:
    dist, idx = tree.query(p)
    inside = (p > 0).all(1) & (p[:, 0] < W) & (p[:, 1] < H)
    m = (dist < tol) & inside
    coef = np.linalg.lstsq(design(pred[m], order), stars[idx[m], :2], rcond=None)[0]
    p = design(pred, order) @ coef
    print('tol', tol, 'matched', int(m.sum()), 'med resid', round(float(np.median(dist[m])), 2))
dist, idx = tree.query(p)
m = (dist < 2.5) & (p > 0).all(1) & (p[:, 0] < W) & (p[:, 1] < H)
xy = (stars[idx[m], 0], stars[idx[m], 1])
w = fit_wcs_from_points(xy, SkyCoord(ra[m] * u.deg, dec[m] * u.deg), projection='TAN', sip_degree=3)
px, py = w.all_world2pix(ra[m], dec[m], 0)
print('stars used', int(m.sum()), 'median err px', round(float(np.median(np.hypot(px - xy[0], py - xy[1]))), 3))
c = w.all_pix2world([[(W - 1) / 2, (H - 1) / 2]], 0)[0]
cd = w.pixel_scale_matrix * 3600
print('center RA %.4f Dec %.4f' % tuple(c))
print('scale arcsec/px', np.sqrt(abs(np.linalg.det(cd))), 'focal mm', 206.265 * 3.72 / np.sqrt(abs(np.linalg.det(cd))))
p0 = np.array(w.all_world2pix([c], 0))[0]
pn = np.array(w.all_world2pix([[c[0], c[1] + 0.2]], 0))[0]
pe = np.array(w.all_world2pix([[c[0] + 0.2 / np.cos(np.radians(c[1])), c[1]]], 0))[0]
print('north vec (array x,y)', (pn - p0).round(), 'east vec', (pe - p0).round())
open(out, 'w').write(w.to_header(relax=True).tostring())
print('wrote', out)
