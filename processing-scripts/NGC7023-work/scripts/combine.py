import os, numpy as np, cv2, warnings
from astropy.io import fits
warnings.filterwarnings('ignore')
W0 = os.path.expanduser('~/NGC7023-work')
oct_ = fits.getdata(W0 + '/stack_oct.fit').astype(np.float32)
_, H, W = oct_.shape
a19 = np.load(W0 + '/A19_on_oct.npy'); m19 = np.load(W0 + '/A19_mask.npy')
M = np.load(W0 + '/M_A19.npy')            # A19_rgb = M @ Oct_rgb  (stars)
Minv = np.linalg.inv(M).astype(np.float32)
neb = np.array([2637., 1639.])             # nebula centre in October pixels (checked on preview)

def bg_fit(img, valid, order=3, bs=128):
    """Smooth sky model per channel: polynomial through sigma-clipped block medians, nebula/bright blocks left out."""
    ny, nx = H // bs, W // bs
    pts = []; vals = []
    for j in range(ny):
        for i in range(nx):
            y0, x0 = j * bs, i * bs
            if not valid[y0:y0 + bs, x0:x0 + bs].all(): continue
            if np.hypot(x0 + bs / 2 - neb[0], y0 + bs / 2 - neb[1]) < 750: continue
            blk = img[:, y0:y0 + bs, x0:x0 + bs].reshape(3, -1)
            pts.append(((x0 + bs / 2) / W - .5, (y0 + bs / 2) / H - .5)); vals.append(np.percentile(blk, 35, axis=1))
    pts = np.array(pts); vals = np.array(vals)
    def design(px, py):
        return np.stack([px ** a * py ** b for a in range(order + 1) for b in range(order + 1 - a)], 1)
    A = design(pts[:, 0], pts[:, 1])
    yy = (np.arange(H) + .5) / H - .5; xx = (np.arange(W) + .5) / W - .5
    X, Y = np.meshgrid(xx[::8], yy[::8])
    out = []
    for c in range(3):
        v = vals[:, c]; keep = np.ones(len(v), bool)
        for it in range(10):
            k = np.linalg.lstsq(A[keep], v[keep], rcond=None)[0]; r = v - A @ k
            sd = 1.4826 * np.median(np.abs(r[keep])); keep = (r < 1.5 * sd) & (r > -3 * sd)
        print('  ch', c, 'blocks', len(v), 'kept', int(keep.sum()), 'resid sd %.6f' % sd)
        small = (design(X.ravel(), Y.ravel()) @ k).reshape(X.shape).astype(np.float32)
        out.append(cv2.resize(small, (W, H), interpolation=cv2.INTER_CUBIC))
    return np.stack(out)

ones = np.ones((H, W), bool)
print('October background'); bgo = bg_fit(oct_, ones)
print('A19 background'); bga = bg_fit(a19, m19)
oct_s = oct_ - bgo
a19_s = np.einsum('ij,jyx->iyx', Minv, a19 - bga)   # into October colour space
a19_s[:, ~m19] = 0
np.save(W0 + '/bg_oct.npy', bgo)

def noise(img, valid):
    ns = []
    for c in range(3):
        d = img[c] - cv2.GaussianBlur(img[c], (0, 0), 3)
        sel = []
        for j in range(H // 256):
            for i in range(W // 256):
                y0, x0 = j * 256, i * 256
                if not valid[y0:y0 + 256, x0:x0 + 256].all(): continue
                if np.hypot(x0 + 128 - neb[0], y0 + 128 - neb[1]) < 750: continue
                blk = d[y0:y0 + 256, x0:x0 + 256]
                sel.append(1.4826 * np.median(np.abs(blk - np.median(blk))))
        ns.append(np.median(sel))
    return np.array(ns)
no = noise(oct_s, ones); na = noise(a19_s, m19)
print('high-pass noise  October', no.round(6), ' A19 (October colour space)', na.round(6))
wa = (no / na) ** 2
print('A19 inverse-variance weight relative to October = 1:', wa.round(3))
# feathered coverage so the seam is invisible: weight ramps to 0 over 60 px inside the A19 footprint
dist = cv2.distanceTransform(m19.astype(np.uint8), cv2.DIST_L2, 5)
feather = np.clip(dist / 60., 0, 1).astype(np.float32)
comb = np.empty_like(oct_s)
for c in range(3):
    w2 = (wa[c] * feather)
    comb[c] = (oct_s[c] + w2 * a19_s[c]) / (1 + w2)
np.save(W0 + '/comb_linear.npy', comb)
np.save(W0 + '/comb_feather.npy', feather)
# measured noise of the combined frame inside the overlap vs October alone
nc = noise(comb, m19 & (feather >= 1))
no2 = noise(oct_s, m19 & (feather >= 1))
print('overlap noise  October alone', no2.round(6), ' combined', nc.round(6), ' improvement', (no2 / nc).round(3))
