import sys, time, json
from common import *
from stars import detect
import sep, astroalign as aa
from scipy.spatial import cKDTree
from multiprocessing import Pool

RUN = sys.argv[1]            # 'Ha-OIII' or 'SII-OIII'
NW = int(sys.argv[2]) if len(sys.argv) > 2 else 3
D = W + '/' + RUN
P = D + '/process'
os.makedirs(P + '/meta', exist_ok=True)
files = sorted(glob.glob(D + '/lights/*.fit'))
N = len(files)
M = np.load(os.path.expanduser('~/scratch/rs/masters.npz'))
DARK, FLAT, HOT = M['dark'], M['flat'], M['hot']
refstars = np.load(os.path.expanduser('~/scratch/rs/refxy_big.npy'))   # R-grid units
REFFLUX = refstars[:300]
OUT = 3008
S = 0.3333333       # OIII-plane -> Ha-plane sampling offset (R-grid px)

def design(x, y, order):
    t = [np.ones_like(x), x, y]
    if order >= 2: t += [x*x, x*y, y*y]
    if order >= 3: t += [x**3, x*x*y, x*y*y, y**3]
    return np.stack(t, 1)

def calibrate(a):
    c = (a - DARK) / FLAT
    # replace hot/cold pixels by same-colour 3x3 median
    for (r, cc) in [(0,0),(0,1),(1,0),(1,1)]:
        p = np.ascontiguousarray(c[r::2, cc::2]); m = cv2.medianBlur(p, 3)
        h = HOT[r::2, cc::2]; p[h] = m[h]; c[r::2, cc::2] = p
    return c

def work(i):
    mf = '%s/meta/%03d.npz' % (P, i)
    if os.path.exists(mf): return i, 'cached'
    t0 = time.time()
    a, h = raw(files[i])
    c = calibrate(a)
    R, G1, G2, B = planes(c)
    O = ((G1 + G2 + B) / 3).astype('float32'); R = np.ascontiguousarray(R, 'float32')
    res = dict(idx=i, name=os.path.basename(files[i]), date=h.get('DATE-OBS', ''))
    res['bgR'] = float(np.median(R)); res['bgO'] = float(np.median(O))
    s, bk = detect(O, thresh=5, minarea=4, maxn=250)
    res['nstars'] = len(s)
    ok = False
    if len(s) >= 15:
        sxy = np.c_[s['x'], s['y']]
        try:
            T, _ = aa.find_transform(sxy, refstars[:250])
            ok = True
        except Exception:
            try:
                T, _ = aa.find_transform(sxy[:120], refstars[:150]); ok = True
            except Exception: ok = False
    if not ok:
        np.savez(mf, **{k: v for k, v in res.items()}, ok=False); return i, 'FAIL align (%d stars)' % len(s)
    # refine with polynomial fit ref -> frame
    s2, bk = detect(O, thresh=4, minarea=3, maxn=900)
    fxy = np.c_[s2['x'], s2['y']]
    ft = T.params @ np.c_[fxy, np.ones(len(fxy))].T
    ft = ft[:2].T                              # frame stars in ref coords
    tree = cKDTree(refstars)
    dist, j = tree.query(ft, distance_upper_bound=2.5)
    good = np.isfinite(dist)
    # unique ref matches
    pairs = {}
    for k in np.where(good)[0]:
        if j[k] not in pairs or dist[k] < dist[pairs[j[k]]]: pairs[j[k]] = k
    jj = np.array(list(pairs.keys())); kk = np.array(list(pairs.values()))
    rx = refstars[jj]; fx = fxy[kk]
    order = 3 if len(jj) > 150 else 2
    keep = np.ones(len(jj), bool)
    for it in range(4):
        A = design((rx[keep, 0]-752)/752, (rx[keep, 1]-752)/752, order)
        cx = np.linalg.lstsq(A, fx[keep, 0], rcond=None)[0]; cy = np.linalg.lstsq(A, fx[keep, 1], rcond=None)[0]
        Aall = design((rx[:, 0]-752)/752, (rx[:, 1]-752)/752, order)
        r = np.hypot(Aall @ cx - fx[:, 0], Aall @ cy - fx[:, 1])
        sig = 1.4826 * np.median(r[keep]) + 1e-3
        keep = r < max(3*sig, 0.15)
    res.update(nmatch=int(keep.sum()), rms=float(np.sqrt(np.mean(r[keep]**2))), order=order,
               rot=float(np.degrees(T.rotation)), fwhm=float(np.median(2.355*np.sqrt(s2['a'][kk[keep]]*s2['b'][kk[keep]]))*2))  # full-res px
    # remap grid
    g = np.arange(0, OUT+1, 32, dtype='float32')
    gu, gv = np.meshgrid(g, g)                       # output full-res coords
    ux = np.minimum(gu, OUT-1)/2.0; vy = np.minimum(gv, OUT-1)/2.0
    Ag = design((ux.ravel()-752)/752, (vy.ravel()-752)/752, order)
    sx = (Ag @ cx).reshape(ux.shape).astype('float32'); sy = (Ag @ cy).reshape(ux.shape).astype('float32')
    from scipy.interpolate import RectBivariateSpline
    uu = np.arange(OUT, dtype='float64')
    def fullmap(m):
        return RectBivariateSpline(g.astype('float64'), g.astype('float64'), m.astype('float64'), kx=1, ky=1)(uu, uu).astype('float32')
    mx = fullmap(sx); my = fullmap(sy)
    outs = {}
    for band, plane, off in (('Ha', R, S), ('OIII', O, 0.0)):
        im = cv2.remap(plane, np.ascontiguousarray(mx + off), np.ascontiguousarray(my + off), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
        msk = cv2.remap(np.ones_like(plane), np.ascontiguousarray(mx + off), np.ascontiguousarray(my + off), cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
        im[msk < 0.999] = np.nan
        mm = np.memmap('%s/reg_%s.f32' % (P, band), dtype='float32', mode='r+', shape=(N, OUT, OUT))
        mm[i] = im; mm.flush(); del mm
    # photometry of reference stars in frame (OIII plane): positions ref->frame
    Af = design((REFFLUX[:, 0]-752)/752, (REFFLUX[:, 1]-752)/752, order)
    px = Af @ cx; py = Af @ cy
    inb = (px > 10) & (px < 1494) & (py > 10) & (py < 1494)
    flux = np.full(len(REFFLUX), np.nan, 'float32')
    d = (O - bk.back()).astype('float32')
    f, fe, fl = sep.sum_circle(d, px[inb], py[inb], 3.0, bkgann=(5, 8))
    flux[inb] = f
    # noise: robust sigma of high-pass (OIII) in central region
    hp = O[300:1200, 300:1200] - cv2.blur(O[300:1200, 300:1200], (5, 5))
    res['noiseO'] = float(1.4826*np.median(np.abs(hp - np.median(hp)))); 
    hp = R[300:1200, 300:1200] - cv2.blur(R[300:1200, 300:1200], (5, 5))
    res['noiseR'] = float(1.4826*np.median(np.abs(hp - np.median(hp))))
    np.savez(mf, **res, ok=True, flux=flux, cx=cx, cy=cy)
    return i, 'ok %.1fs n=%d rms=%.2f rot=%.1f fwhm=%.1f' % (time.time()-t0, res['nmatch'], res['rms'], res['rot'], res['fwhm'])

if __name__ == '__main__':
    for band in ('Ha', 'OIII'):
        fn = '%s/reg_%s.f32' % (P, band)
        if not os.path.exists(fn):
            np.memmap(fn, dtype='float32', mode='w+', shape=(N, OUT, OUT)).flush()
    with Pool(NW) as pool:
        for i, msg in pool.imap_unordered(work, range(N)):
            print(i, msg, flush=True)
