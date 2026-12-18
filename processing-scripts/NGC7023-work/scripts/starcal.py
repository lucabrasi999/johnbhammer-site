import os, sys, glob, numpy as np, warnings, rawpy
from astropy.io import fits
from astropy.wcs import WCS
from scipy.spatial import cKDTree
warnings.filterwarnings('ignore')
W0 = os.path.expanduser('~/NGC7023-work')
src = sys.argv[1] if len(sys.argv) > 1 else W0 + '/comb_linear.npy'
d = np.load(src); _, H, W = d.shape
wo = WCS(fits.Header.fromstring(open(W0 + '/wcs_oct.hdr').read()))
g = np.genfromtxt(W0 + '/gaia/field.csv', delimiter=',', skip_header=1)
x, y = wo.all_world2pix(g[:, 0], g[:, 1], 0)
ok = (x > 40) & (x < W - 40) & (y > 40) & (y < H - 40)
g, x, y = g[ok], x[ok], y[ok]
tree = cKDTree(np.c_[x, y])
iso = np.array([len(tree.query_ball_point([x[i], y[i]], 26)) == 1 for i in range(len(x))])
sel = iso & (g[:, 2] > 10.0) & (g[:, 2] < 13.5)
g, x, y = g[sel], x[sel], y[sel]
R = 30
gy_, gx_ = np.mgrid[-R:R + 1, -R:R + 1]
rows = []
for xi, yi, G, c in zip(x, y, g[:, 2], g[:, 3]):
    ix, iy = int(round(xi)), int(round(yi))
    cut = d[:, iy - R:iy + R + 1, ix - R:ix + R + 1]
    s = cut[1] - np.median(cut[1]); p = np.clip(s, 0, None) * (np.hypot(gx_, gy_) < 6)
    if p.sum() <= 0: continue
    cx, cy = (p * gx_).sum() / p.sum(), (p * gy_).sum() / p.sum()
    r2 = np.hypot(gx_ - cx, gy_ - cy)
    ap = r2 < 8; an = (r2 > 13) & (r2 < 22)
    bg = np.median(cut[:, an], axis=1)
    f = (cut[:, ap] - bg[:, None]).sum(1)
    if (f <= 0).any(): continue
    if cut[:, r2 < 5].max() > 0.17: continue
    rows.append((G, c, *f))
rows = np.array(rows); print('stars', len(rows))
col = rows[:, 1]; F = rows[:, 2:5]
def fit(v):
    m = np.ones(len(v), bool)
    for it in range(8):
        p = np.polyfit(col[m] - 0.82, v[m], 1); res = v - np.polyval(p, col - 0.82)
        sd = 1.4826 * np.median(np.abs(res[m])); m = np.abs(res) < 2.5 * sd
    return p, sd, int(m.sum())
out = {}
for name, v in (('R/G', F[:, 0] / F[:, 1]), ('B/G', F[:, 2] / F[:, 1])):
    p, sd, n = fit(v); out[name] = p
    print('%s at G2V %.4f  slope %.3f /mag  scatter %.4f  n %d' % (name, p[1], p[0], sd, n))
kr, kb = out['R/G'][1], out['B/G'][1]
mul = np.array([1 / kr, 1.0, 1 / kb]); print('multipliers (R,G,B)', mul.round(4))
cr2 = sorted(glob.glob(W0 + '/nights/O19/lights/*'))[0]
with rawpy.imread(os.path.realpath(cr2)) as r: xyz_cam = r.rgb_xyz_matrix[:3].astype(float)
srgb_xyz = np.array([[0.4124564, 0.3575761, 0.1804375], [0.2126729, 0.7151522, 0.0721750], [0.0193339, 0.1191920, 0.9503041]])
cam_rgb = xyz_cam @ srgb_xyz; cam_rgb /= cam_rgb.sum(1, keepdims=True)
Mx = np.linalg.inv(cam_rgb); print('camera matrix\n', Mx.round(4))
np.savez(W0 + '/cal.npz', mul=mul, M=Mx)
# ---- compare calibrated star colours with blackbody expectation for their Gaia BP-RP
def g_(l, mu, s1, s2):
    s = np.where(l < mu, s1, s2); return np.exp(-0.5 * ((l - mu) / s) ** 2)
lam = np.arange(380, 781, 1.0)
xb = 1.056 * g_(lam, 599.8, 37.9, 31.0) + 0.362 * g_(lam, 442.0, 16.0, 26.7) - 0.065 * g_(lam, 501.1, 20.4, 26.2)
yb = 0.821 * g_(lam, 568.8, 46.9, 40.5) + 0.286 * g_(lam, 530.9, 16.3, 31.1)
zb = 1.217 * g_(lam, 437.0, 11.8, 36.0) + 0.681 * g_(lam, 459.0, 26.0, 13.8)
XYZ2RGB = np.linalg.inv(srgb_xyz)
def bb_rgb(T):
    l = lam * 1e-9
    B = l ** -5 / (np.exp(1.4388e-2 / (l * T)) - 1)
    return XYZ2RGB @ np.array([(B * xb).sum(), (B * yb).sum(), (B * zb).sum()])
cT = np.array([-0.1, 0.0, 0.22, 0.38, 0.55, 0.77, 0.82, 0.98, 1.2, 1.43, 1.83, 2.5, 3.5])
Tt = np.array([11000, 9700, 8080, 7220, 6500, 5930, 5770, 5280, 4800, 4410, 3850, 3400, 3000.])
ref = bb_rgb(5770.)
cal = (F * mul) @ Mx.T          # calibrated linear sRGB-like star colours
exp = np.array([bb_rgb(np.interp(c, cT, Tt)) / ref for c in col])
meas_r, meas_b = cal[:, 0] / cal[:, 1], cal[:, 2] / cal[:, 1]
exp_r, exp_b = exp[:, 0] / exp[:, 1], exp[:, 2] / exp[:, 1]
refm = np.median((cal[np.abs(col - 0.82) < 0.05]), axis=0); print('G2V calibrated colour (should be ~equal)', (refm / refm[1]).round(3))
for lo, hi in [(0.2, 0.5), (0.5, 0.7), (0.7, 0.95), (0.95, 1.2), (1.2, 1.6), (1.6, 2.2)]:
    k = (col >= lo) & (col < hi)
    if k.sum() < 5: continue
    print('BP-RP %.2f-%.2f n=%3d  R/G meas %.3f exp %.3f | B/G meas %.3f exp %.3f' % (lo, hi, k.sum(), np.median(meas_r[k] / (refm[0] / refm[1])), np.median(exp_r[k]), np.median(meas_b[k] / (refm[2] / refm[1])), np.median(exp_b[k])))

# ---- star-based correction of the colour matrix (the Antlia triband filter changes the camera's effective response)
from scipy.optimize import least_squares
use = (col > 0.35) & (col < 1.8)
u = cal[use]; ex = exp[use]
er, eb = ex[:, 0] / ex[:, 1], ex[:, 2] / ex[:, 1]
def Cmat(p):
    return np.array([[1 - p[0] - p[1], p[0], p[1]], [p[2], 1 - p[2] - p[3], p[3]], [p[4], p[5], 1 - p[4] - p[5]]])
lam_reg = float(sys.argv[2]) if len(sys.argv) > 2 else 0.5
def resid(p):
    C = Cmat(p); v = u @ C.T
    return np.r_[v[:, 0] / v[:, 1] - er, v[:, 2] / v[:, 1] - eb, lam_reg * np.sqrt(len(u)) * 0.05 * p]
sol = least_squares(resid, np.zeros(6), loss='soft_l1', f_scale=0.05)
C = Cmat(sol.x); print('correction C (rows sum to 1):\n', C.round(4))
T = C @ Mx @ np.diag(mul); print('final camera->sRGB-linear matrix T (G2V white, rows sum:', T.sum(1).round(3), ')\n', T.round(4))
np.savez(W0 + '/cal2.npz', T=T, C=C, mul=mul, Mx=Mx)
cal2 = F @ T.T
m2r, m2b = cal2[:, 0] / cal2[:, 1], cal2[:, 2] / cal2[:, 1]
ref2 = np.median(cal2[np.abs(col - 0.82) < 0.05], axis=0)
print('after correction (G2V reference colour %s)' % (ref2 / ref2[1]).round(3))
for lo, hi in [(0.2, 0.5), (0.5, 0.7), (0.7, 0.95), (0.95, 1.2), (1.2, 1.6), (1.6, 2.2)]:
    k = (col >= lo) & (col < hi)
    if k.sum() < 5: continue
    print('BP-RP %.2f-%.2f n=%3d  R/G meas %.3f exp %.3f | B/G meas %.3f exp %.3f' % (lo, hi, k.sum(), np.median(m2r[k] / (ref2[0] / ref2[1])), np.median(exp_r[k]), np.median(m2b[k] / (ref2[2] / ref2[1])), np.median(exp_b[k])))
