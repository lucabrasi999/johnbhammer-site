from common import *
import sep
from stars import detect
def ld(p): return read_fits(p)[0][0]
SA = W + '/SII-OIII/stacks'; HB = W + '/Ha-OIII/stacks'
S = {'SII': ld(SA + '/SII_stack_SII-OIII_run.fit'), 'OIII_A': ld(SA + '/OIII_stack_SII-OIII_run.fit'),
     'Ha': ld(HB + '/Ha_stack_Ha-OIII_run.fit'), 'OIII_B': ld(HB + '/OIII_stack_Ha-OIII_run.fit')}
old = {'Ha_old': ld(ARC + '/Ha_stacked.fit'), 'OIII_old': ld(ARC + '/OIII_stacked.fit')}
def hp_noise(a, box=(1200, 1000, 400)):   # sigma of high-pass in a patch
    y, x, s = box; p = a[y:y+s, x:x+s].astype('float32'); p = np.nan_to_num(p, nan=np.nanmedian(p))
    d = p - cv2.blur(p, (5, 5)); return 1.4826 * np.median(np.abs(d - np.median(d))) * 1.0 / np.sqrt(1 - 1/25)
for k, a in S.items(): print(k, 'median', round(float(np.nanmedian(a[::9, ::9])), 1), 'hp noise (patch)', round(float(hp_noise(a)), 2))
# star-based scale between OIII runs and star position agreement
ref = np.load('refxy_big.npy')[:300] * 2.0
def phot(a, r=6.0):
    a = np.nan_to_num(a.astype('float32'), nan=float(np.nanmedian(a)))
    bk = sep.Background(np.ascontiguousarray(a), bw=128, bh=128); d = a - bk.back()
    f, fe, fl = sep.sum_circle(d, ref[:, 0], ref[:, 1], r, bkgann=(9, 14)); return f
fA, fB = phot(S['OIII_A']), phot(S['OIII_B'])
okk = np.isfinite(fA) & np.isfinite(fB) & (fB > 0) & (fA > 0)
kstar = float(np.median(fA[okk] / fB[okk])); print('OIII star-flux ratio A/B median', round(kstar, 3), 'scatter(MAD)', round(float(1.4826*np.median(np.abs(fA[okk]/fB[okk]-kstar))), 3), 'n', int(okk.sum()))
# Ha vs OIII (run B) alignment: centroids of the same reference stars
def cent(a):
    o, b = detect(np.nan_to_num(a, nan=float(np.nanmedian(a))), thresh=8, minarea=6, maxn=500); return np.c_[o['x'], o['y']]
from scipy.spatial import cKDTree
cO, cH, cA, cOld = cent(S['OIII_B']), cent(S['Ha']), cent(S['OIII_A']), cent(old['OIII_old'] * 1000)
def offs(c1, c2):
    d, j = cKDTree(c2).query(c1, distance_upper_bound=2.0); m = np.isfinite(d); dv = c2[j[m]] - c1[m]
    return int(m.sum()), np.round(np.median(dv, 0), 3), np.round(1.4826 * np.median(np.abs(dv - np.median(dv, 0)), 0), 3)
print('star offsets (px, full-res grid), n / median dx,dy / scatter')
print(' OIII_B -> old OIII stack :', offs(cO, cOld))
print(' Ha     -> OIII_B         :', offs(cH, cO))
print(' OIII_A -> OIII_B         :', offs(cA, cO))
# nebula-based scale (star-masked, 24px bins, background-subtracted)
def binned(a, b=24):
    a = np.nan_to_num(a, nan=np.nan); h = a.shape[0] // b * b
    return a[:h, :h].reshape(h // b, b, h // b, b)
mask = (S['OIII_B'] > np.nanmedian(S['OIII_B']) + 25*hp_noise(S['OIII_B'])) | (S['OIII_A'] > np.nanmedian(S['OIII_A']) + 25*hp_noise(S['OIII_A']))
mask = cv2.dilate(mask.astype('uint8'), np.ones((15, 15), 'uint8')).astype(bool)
def bm(a): 
    x = np.where(mask, np.nan, a); b = binned(x); return np.nanmedian(b.reshape(b.shape[0], 24, b.shape[2], 24).transpose(0,2,1,3).reshape(b.shape[0], b.shape[2], -1), 2)
import warnings; warnings.simplefilter('ignore')
bA, bB = bm(S['OIII_A']), bm(S['OIII_B']); v = np.isfinite(bA) & np.isfinite(bB)
# low-order gradient removal: fit plane+quadratic to each, regress residual on residual
yy, xx = np.mgrid[0:bA.shape[0], 0:bA.shape[1]]; G = np.stack([np.ones(v.sum()), xx[v], yy[v], xx[v]**2, xx[v]*yy[v], yy[v]**2], 1)
def resid(b): c = np.linalg.lstsq(G, b[v], rcond=None)[0]; return b[v] - G @ c
rA, rB = resid(bA), resid(bB)
print('nebula-structure slope A vs B (after quadratic bg removal): %.3f  corr %.3f  (n bins %d)' % (np.polyfit(rB, rA, 1)[0], np.corrcoef(rA, rB)[0, 1], v.sum()))
np.savez('verify_out.npz', kstar=kstar)
