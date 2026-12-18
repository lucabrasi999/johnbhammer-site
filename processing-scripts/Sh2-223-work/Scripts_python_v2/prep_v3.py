import sys, warnings; warnings.simplefilter('ignore'); sys.path.insert(0,'.')
from common import *
from fitsio2 import write
from scipy.ndimage import median_filter, zoom
O = W + '/Stacks_v2'; P = W + '/Proc_v3/in'; os.makedirs(P, exist_ok=True)
r0, r1, c0, c1 = np.load(os.path.expanduser('~/scratch/rs/crop.npy'))
sl = (slice(r0, r1+1), slice(c0, c1+1))
names = {'Ha': 'Ha_from_HaOIII-filter_79x180s.fit', 'SII': 'SII_from_SIIOIII-filter_26x180s.fit', 'OIII': 'OIII_combined_both_filters_105x180s.fit'}
def bgmodel(a, deg=3, blk=32, nit=8, kclip=1.2):
    H, Wd = a.shape; h, w = H // blk, Wd // blk
    b = np.median(a[:h*blk, :w*blk].reshape(h, blk, w, blk).swapaxes(1, 2).reshape(h, w, -1), axis=2)
    yy, xx = np.mgrid[0:h, 0:w]; y = (yy / (h-1) * 2 - 1).ravel(); x = (xx / (w-1) * 2 - 1).ravel()
    terms = [(i, j) for i in range(deg+1) for j in range(deg+1-i)]
    A = np.stack([x**i * y**j for i, j in terms], 1); z = b.ravel(); m = np.ones_like(z, bool)
    for _ in range(nit):
        c = np.linalg.lstsq(A[m], z[m], rcond=None)[0]; res = z - A @ c
        s = 1.4826 * np.median(np.abs(res[m] - np.median(res[m])))
        m = res < kclip * s   # one-sided: reject nebulosity (positive) but keep dark side
    fit = (A @ c).reshape(h, w)
    full = zoom(fit, (H / h, Wd / w), order=3, mode='nearest')
    # exact size
    out = np.empty((H, Wd), np.float32); hh, ww = min(H, full.shape[0]), min(Wd, full.shape[1]); out[:] = full[-1, -1]; out[:hh, :ww] = full[:hh, :ww]
    return out, m.mean()
S = 65535.0; ped = 0.002
res = {}
for k, v in names.items():
    a = read_fits(O + '/' + v)[0][0][sl].astype(np.float32)
    bg, f = bgmodel(a)
    b = (a - bg) / S + ped
    print(k, 'bg range %.1f..%.1f ADU' % (bg.min(), bg.max()), 'kept frac %.2f' % f, 'median after %.5f' % np.median(b), 'p99.9 %.4f max %.3f' % (np.percentile(b, 99.9), b.max()))
    write(P + '/%s_lin.fit' % k, np.clip(b, 0, None).astype(np.float32), [])
    res[k] = b
U = read_fits(O + '/UVIR_RGB_linear_71x30s.fit')[0][:, r0:r1+1, c0:c1+1].astype(np.float32)
out = []
for i, n in enumerate('RGB'):
    bg, f = bgmodel(U[i], kclip=1.0); b = (U[i] - bg) / S + ped; out.append(np.clip(b, 0, None)); print('UVIR', n, 'median %.5f p99.9 %.4f' % (np.median(b), np.percentile(b, 99.9)))
write_fits(P + '/UVIR_RGB_lin.fit', np.stack(out).astype(np.float32))
