import sys, os, numpy as np, warnings
from scipy import ndimage
from scipy.spatial import cKDTree
from astropy.io import fits
from astropy.coordinates import SkyCoord
import astropy.units as u
from astropy.wcs.utils import fit_wcs_from_points
warnings.filterwarnings('ignore')
src, ra0d, dec0d, out = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
W0 = os.path.expanduser('~/NGC6960-work')
d = fits.getdata(src).astype(np.float32)
img = d[1] + d[2] * 0.5 + d[0] * 0.5
H, W = img.shape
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
g = g[np.argsort(g[:, 2])]
ra, dec = g[:, 0], g[:, 1]
ra0, dec0 = np.radians(ra0d), np.radians(dec0d)
r, dd = np.radians(ra), np.radians(dec)
den = np.sin(dec0) * np.sin(dd) + np.cos(dec0) * np.cos(dd) * np.cos(r - ra0)
xi = np.cos(dd) * np.sin(r - ra0) / den
eta = (np.cos(dec0) * np.sin(dd) - np.sin(dec0) * np.cos(dd) * np.cos(r - ra0)) / den
cen = np.array([W / 2, H / 2])
sc0 = 206265 * 3.72e-3 / 360
cat = np.c_[xi, eta] * 206265 / sc0          # catalogue offsets in pixels at nominal 360 mm, tangent plane
# thin image star list (separation > 30 px) and keep centre region for the vote
S = stars[:, :2]; keep = []
for i in range(len(S)):
    if len(keep) == 0 or (np.hypot(*(S[keep] - S[i]).T) > 30).all(): keep.append(i)
    if len(keep) >= 3000: break
stars = stars[keep]; S = stars[:, :2]
tree = cKDTree(S)
B = S[:250] - cen
B = B[np.hypot(*B.T) < 1600]
A0 = cat[:400]
A0 = A0[np.hypot(*A0.T) < 1600][:130]
print('vote stars: image', len(B), 'catalogue', len(A0))
best = (0,)
rng = 1400.; bw = 10.; nb = int(2 * rng / bw)
for par in (1, -1):
    for scale in (0.985, 1.0, 1.015, 1.03):
        for th in np.radians(np.arange(0, 360, 0.2)):
            c, s_ = np.cos(th), np.sin(th)
            R = scale * np.array([[c, -s_], [s_, c]])
            A = (A0 * [par, 1]) @ R.T
            df = (B[None, :, :] - A[:, None, :]).reshape(-1, 2)
            ix = ((df[:, 0] + rng) / bw).astype(int); iy = ((df[:, 1] + rng) / bw).astype(int)
            ok = (ix >= 0) & (ix < nb) & (iy >= 0) & (iy < nb)
            h = np.bincount(ix[ok] * nb + iy[ok], minlength=nb * nb)
            k = int(h.argmax())
            if h[k] > best[0]:
                best = (int(h[k]), par, scale, th, np.array([(k // nb + .5) * bw - rng, (k % nb + .5) * bw - rng]), R)
    print('done parity', par, 'best so far', best[:4], flush=True)
n, par, scale, th, t0, R = best
print('vote peak', n, 'parity', par, 'scale', scale, 'angle', round(float(np.degrees(th)), 2), 'offset', t0.round())
# refine offset with all stars
pred = (cat * [par, 1]) @ R.T + cen + t0
def design(p, order):
    q = (p - cen) / 3000
    return np.stack([q[:, 0] ** i * q[:, 1] ** (n_ - i) for n_ in range(order + 1) for i in range(n_ + 1)], 1)
p = pred.copy()
for tol, order in [(30, 1), (20, 1), (12, 2), (8, 3), (5, 3), (3, 3), (3, 3)]:
    dist, idx = tree.query(p)
    inside = (p > 0).all(1) & (p[:, 0] < W) & (p[:, 1] < H)
    m = (dist < tol) & inside
    coef = np.linalg.lstsq(design(pred[m], order), stars[idx[m], :2], rcond=None)[0]
    p = design(pred, order) @ coef
    print('tol', tol, 'matched', int(m.sum()), 'med resid', round(float(np.median(dist[m])), 2), flush=True)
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
