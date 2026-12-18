import sys, time
from common import *
from stars import detect
import sep, astroalign as aa
from scipy.spatial import cKDTree
from scipy.interpolate import RectBivariateSpline
from multiprocessing import Pool
NW = int(sys.argv[1]) if len(sys.argv) > 1 else 3
D = W + '/UVIR'; P = D + '/process'
os.makedirs(P + '/meta', exist_ok=True)
files = sorted(glob.glob(D + '/lights/*.fit')); N = len(files)
M = np.load(os.path.expanduser('~/scratch/rs/masters.npz')); FLAT, HOT180 = M['flat'], M['hot']
DK = os.path.expanduser('~/scratch/rs/uvir_dark.npy')
if not os.path.exists(DK):
    d30 = master(sorted(glob.glob(D + '/darks/*.fit'))); np.save(DK, d30)
DARK = np.load(DK)
# extra hot pixels from the 30 s dark
HOT = HOT180.copy()
for (r, c) in [(0,0),(0,1),(1,0),(1,1)]:
    p = DARK[r::2, c::2].astype('float32'); m = cv2.medianBlur(p, 5); d = p - m
    mad = 1.4826*np.median(np.abs(d - np.median(d))); HOT[r::2, c::2] |= np.abs(d) > 8*mad
# CFA equalisation: scale R,G,B planes so a white flat is equal in all (as Siril -equalize_cfa)
fl = np.median(np.stack([raw(f)[0] for f in sorted(glob.glob(D + '/flats/*.fit'))[:9]]), 0) if False else None
EQ = {'R': 40960/22575., 'G': 1.0, 'B': 40960/32935.}     # from the measured channel means of the flats (R 22575, G 40960, B 32935)
refstars = np.load(os.path.expanduser('~/scratch/rs/refxy_big.npy')); REFFLUX = refstars[:300]
OUT = 3008
def design(x, y, order):
    t = [np.ones_like(x), x, y]
    if order >= 2: t += [x*x, x*y, y*y]
    if order >= 3: t += [x**3, x*x*y, x*y*y, y**3]
    return np.stack(t, 1)
def calibrate(a):
    c = (a - DARK) / FLAT
    for (r, cc) in [(0,0),(0,1),(1,0),(1,1)]:
        p = np.ascontiguousarray(c[r::2, cc::2]); m = cv2.medianBlur(p, 3); h = HOT[r::2, cc::2]; p[h] = m[h]; c[r::2, cc::2] = p
    return c
def demosaic(c):
    R = np.zeros_like(c); G = np.zeros_like(c); B = np.zeros_like(c)
    R[0::2, 0::2] = c[0::2, 0::2] * EQ['R']; G[0::2, 1::2] = c[0::2, 1::2]; G[1::2, 0::2] = c[1::2, 0::2]; B[1::2, 1::2] = c[1::2, 1::2] * EQ['B']
    kg = np.array([[0,1,0],[1,4,1],[0,1,0]], 'float32')/4; kr = np.array([[1,2,1],[2,4,2],[1,2,1]], 'float32')/4
    return cv2.filter2D(R, -1, kr), cv2.filter2D(G, -1, kg), cv2.filter2D(B, -1, kr)
def work(i):
    mf = '%s/meta/%03d.npz' % (P, i)
    if os.path.exists(mf): return i, 'cached'
    t0 = time.time(); a, h = raw(files[i]); c = calibrate(a)
    R, G1, G2, B = planes(c); O = ((G1 + G2 + B)/3).astype('float32')
    res = dict(idx=i, name=os.path.basename(files[i]), date=h.get('DATE-OBS', ''))
    res['bgO'] = float(np.median(O)); s, bk = detect(O, thresh=5, minarea=4, maxn=250); res['nstars'] = len(s)
    ok = False
    if len(s) >= 15:
        sxy = np.c_[s['x'], s['y']]
        try: T, _ = aa.find_transform(sxy, refstars[:250]); ok = True
        except Exception:
            try: T, _ = aa.find_transform(sxy[:120], refstars[:150]); ok = True
            except Exception: ok = False
    if not ok: np.savez(mf, **res, ok=False); return i, 'FAIL align (%d stars)' % len(s)
    s2, bk = detect(O, thresh=4, minarea=3, maxn=900); fxy = np.c_[s2['x'], s2['y']]
    ft = (T.params @ np.c_[fxy, np.ones(len(fxy))].T)[:2].T
    dist, j = cKDTree(refstars).query(ft, distance_upper_bound=2.5); pairs = {}
    for k in np.where(np.isfinite(dist))[0]:
        if j[k] not in pairs or dist[k] < dist[pairs[j[k]]]: pairs[j[k]] = k
    jj = np.array(list(pairs.keys())); kk = np.array(list(pairs.values())); rx = refstars[jj]; fx = fxy[kk]
    order = 3 if len(jj) > 150 else 2; keep = np.ones(len(jj), bool)
    for it in range(4):
        A = design((rx[keep,0]-752)/752, (rx[keep,1]-752)/752, order)
        cx = np.linalg.lstsq(A, fx[keep,0], rcond=None)[0]; cy = np.linalg.lstsq(A, fx[keep,1], rcond=None)[0]
        Aall = design((rx[:,0]-752)/752, (rx[:,1]-752)/752, order)
        r = np.hypot(Aall@cx - fx[:,0], Aall@cy - fx[:,1]); sig = 1.4826*np.median(r[keep]) + 1e-3; keep = r < max(3*sig, 0.15)
    res.update(nmatch=int(keep.sum()), rms=float(np.sqrt(np.mean(r[keep]**2))), rot=float(np.degrees(T.rotation)),
               fwhm=float(np.median(2.355*np.sqrt(s2['a'][kk[keep]]*s2['b'][kk[keep]]))*2))
    g = np.arange(0, OUT+1, 32, dtype='float64'); gu, gv = np.meshgrid(g, g)
    ux = np.minimum(gu, OUT-1)/2.0; vy = np.minimum(gv, OUT-1)/2.0
    Ag = design((ux.ravel()-752)/752, (vy.ravel()-752)/752, order)
    sx = (Ag@cx).reshape(ux.shape); sy = (Ag@cy).reshape(ux.shape)
    uu = np.arange(OUT, dtype='float64')
    full = lambda m: RectBivariateSpline(g, g, m, kx=1, ky=1)(uu, uu)
    mx = (2*full(sx) + 0.6667).astype('float32'); my = (2*full(sy) + 0.6667).astype('float32')    # O-plane index -> full-res physical coordinate
    chans = demosaic(c)
    msk = cv2.remap(np.ones((OUT, OUT), 'float32'), mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
    mm = np.memmap(P + '/reg_rgb.f32', dtype='float32', mode='r+', shape=(N, 3, OUT, OUT))
    for ch in range(3):
        im = cv2.remap(np.ascontiguousarray(chans[ch], 'float32'), mx, my, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
        im[msk < 0.999] = np.nan; mm[i, ch] = im
    mm.flush(); del mm
    Af = design((REFFLUX[:,0]-752)/752, (REFFLUX[:,1]-752)/752, order); px = Af@cx; py = Af@cy
    inb = (px > 10) & (px < 1494) & (py > 10) & (py < 1494); flux = np.full(len(REFFLUX), np.nan, 'float32')
    d = (O - bk.back()).astype('float32'); f, fe, fl_ = sep.sum_circle(d, px[inb], py[inb], 3.0, bkgann=(5, 8)); flux[inb] = f
    hpv = O[300:1200, 300:1200] - cv2.blur(O[300:1200, 300:1200], (5, 5)); res['noiseO'] = float(1.4826*np.median(np.abs(hpv - np.median(hpv))))
    cb = [float(np.median(chn[600:2400:5, 600:2400:5])) for chn in chans]; res['bgR'], res['bgG'], res['bgB'] = cb
    np.savez(mf, **res, ok=True, flux=flux, cx=cx, cy=cy)
    return i, 'ok %.1fs n=%d rms=%.2f rot=%.1f fwhm=%.1f' % (time.time()-t0, res['nmatch'], res['rms'], res['rot'], res['fwhm'])
if __name__ == '__main__':
    fn = P + '/reg_rgb.f32'
    if not os.path.exists(fn): np.memmap(fn, dtype='float32', mode='w+', shape=(N, 3, OUT, OUT)).flush()
    with Pool(NW) as pool:
        for i, msg in pool.imap_unordered(work, range(N)): print(i, msg, flush=True)
