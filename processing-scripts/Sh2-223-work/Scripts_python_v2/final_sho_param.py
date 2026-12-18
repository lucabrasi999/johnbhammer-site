import sys, warnings; warnings.simplefilter('ignore'); sys.path.insert(0,'.')
from common import *
import cv2
O = W + '/Proc_v3/out'
S = 2   # scale vs. the 2x-binned prototype
def q(a): return cv2.resize(a, (a.shape[1]//4, a.shape[0]//4), interpolation=cv2.INTER_AREA)
def up(a, shape): return cv2.resize(a, (shape[1], shape[0]), interpolation=cv2.INTER_CUBIC)
def hp_clip(g, sig_big, nit=4, k=0.5):
    sd = np.std((g - cv2.GaussianBlur(g,(0,0),6*S))[1200:1600, 1200:1600])
    s4 = q(g); sb = sig_big / 4; t = cv2.GaussianBlur(s4, (0,0), sb)
    for _ in range(nit):
        t = cv2.GaussianBlur(np.minimum(s4, t + k * sd * 4), (0,0), sb)
    return g - up(t, g.shape)
B = {k: read_fits('%s/%s_c_lin.fit' % (O, k))[0][0] for k in ['SII','Ha','OIII']}
E = lambda n, d: float(os.environ.get(n, d))
sig_big, bp, cs, t0, t1, sat, gamma, pmax, lsm = 130*S, E('BP',35), 14*S, 0.8, 3.5, 0.9, E('GAM',12), 99.8, E('LSM',3)
OUT = os.environ.get('OUT', 'SHO_starless_hp_v4')
wl = (0.15, 0.50, 0.35); M = {}
for k, g in B.items():
    h = hp_clip(g, sig_big); s3 = cv2.GaussianBlur(h, (0,0), 3*S)
    bg = np.percentile(s3[::4, ::4], 40); amp = np.percentile(s3[::4, ::4], 99.7) - bg
    M[k] = (h - bg) / amp; print(k, 'bg %.7f amp %.7f' % (bg, amp))

s = read_fits(O + '/UVIR_stars_only_lin.fit')[0][:, 24:24+2799, 12:12+2833]
lum = s.mean(0); ls = cv2.GaussianBlur(lum, (0,0), 1.0); mask = np.zeros(lum.shape, bool)
for thr, r in [(0.4, 45), (0.15, 26), (0.1, 12)]:
    core = (ls > thr).astype(np.uint8)
    d = cv2.distanceTransform(1 - core, cv2.DIST_L2, 3); mask |= d < r
print('star mask fraction %.3f' % mask.mean())
np.save(os.path.expanduser('~/scratch/rs/starmask_full.npy'), mask)
def fill(a, m):
    q = 4; h, w = a.shape[0] // q, a.shape[1] // q
    a4 = cv2.resize(a, (w, h), interpolation=cv2.INTER_AREA); m4 = cv2.resize(m.astype(np.float32), (w, h), interpolation=cv2.INTER_AREA) > 0.02
    good = (~m4).astype(np.float32); todo = m4.copy(); f4 = a4.copy()
    for sg in (2, 6, 16, 40):
        num = cv2.GaussianBlur(a4 * good, (0,0), sg); den = cv2.GaussianBlur(good, (0,0), sg)
        ok = todo & (den > 0.15); f4[ok] = num[ok] / den[ok]; todo &= ~ok
    up = cv2.resize(f4, (a.shape[1], a.shape[0]), interpolation=cv2.INTER_CUBIC)
    out = a.copy(); out[m] = up[m]; return out
for k in M: M[k] = fill(M[k], mask)
L = sum(w * M[k] for w, k in zip(wl, ['SII','Ha','OIII'])); L = cv2.GaussianBlur(L, (0,0), lsm)
Cr = np.stack([up(cv2.GaussianBlur(q(M[k]), (0,0), cs/4), M[k].shape) for k in ['SII','Ha','OIII']])
Cm = Cr.mean(0); sig = 1.4826 * np.median(np.abs(Cm[::4, ::4] - np.median(Cm[::4, ::4])))
w = np.clip((Cm - t0 * sig) / ((t1 - t0) * sig), 0, 1)
C = np.clip(Cr, 0.5 * sig, None); ratio = 1 + sat * w[None] * (C / C.mean(0) - 1)
lo = np.percentile(L[::4, ::4], bp); hi = np.percentile(L[::4, ::4], pmax)
x = np.clip((L - lo) / (hi - lo), 0, 1); x = np.arcsinh(gamma * x) / np.arcsinh(gamma)
rgb = np.clip(x[None] * ratio, 0, 1).astype(np.float32)
write_fits(O + '/' + OUT + '.fit', rgb)
np.save(os.path.expanduser('~/scratch/rs/L_x.npy'), x.astype(np.float32))
print('saved', rgb.shape, 'medians', [round(float(np.median(c)), 4) for c in rgb])
