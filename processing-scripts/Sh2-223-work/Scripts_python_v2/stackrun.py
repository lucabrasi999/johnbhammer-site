import sys, time
from common import *
from meta import table
RUN, BAND = sys.argv[1], sys.argv[2]          # BAND in Ha | OIII  (Ha = red-pixel band: Halpha or SII depending on filter)
LABEL = {'Ha-OIII': {'Ha': 'Ha', 'OIII': 'OIII'}, 'SII-OIII': {'Ha': 'SII', 'OIII': 'OIII'}}[RUN][BAND]
OUT = 3008
D = W + '/' + RUN; P = D + '/process'
rows, ok, tr = table(RUN)
N = len(rows)
good = np.where(ok & np.isfinite(tr) & (tr > 0.6))[0]
bg = np.array([r['bgR' if BAND == 'Ha' else 'bgO'] for r in rows], 'float64')
nz = np.array([r.get('noiseR' if BAND == 'Ha' else 'noiseO', np.nan) for r in rows], 'float64')
w = (tr / nz) ** 2
w = w[good] / w[good].mean()
bgref = float(np.median(bg[good]))
print(RUN, BAND, 'frames used', len(good), 'of', N, 'weights min/max', w.min().round(2), w.max().round(2), flush=True)
mm = np.memmap('%s/reg_%s.f32' % (P, BAND), dtype='float32', mode='r', shape=(N, OUT, OUT))
stack = np.zeros((OUT, OUT), 'float32'); cnt = np.zeros((OUT, OUT), 'uint8')
K = 3.0; H = 64; t0 = time.time()
for r0 in range(0, OUT, H):
    r1 = min(r0 + H, OUT)
    x = np.stack([mm[i, r0:r1] for i in good]).astype('float32')
    x = (x - bg[good][:, None, None].astype('float32')) / tr[good][:, None, None].astype('float32') + bgref
    med = np.nanmedian(x, 0)
    sd = 1.4826 * np.nanmedian(np.abs(x - med), 0) + 1e-3
    m = np.isfinite(x) & (np.abs(x - med) < K * sd)
    ww = w[:, None, None].astype('float32')
    for it in range(3):
        wm = ww * m
        mu = np.nansum(np.where(m, x, 0) * ww, 0) / np.maximum(wm.sum(0), 1e-6)
        n = m.sum(0)
        var = (np.where(m, x - mu, 0) ** 2).sum(0) / np.maximum(n - 1, 1)
        sd = np.sqrt(var) + 1e-3
        m = np.isfinite(x) & (np.abs(x - mu) < K * sd)
    wm = ww * m
    stack[r0:r1] = np.where(m.any(0), (np.where(m, x, 0) * ww).sum(0) / np.maximum(wm.sum(0), 1e-6), np.nan)
    cnt[r0:r1] = m.sum(0)
    if (r0 // H) % 8 == 0: print('strip', r0, '%.0fs' % (time.time() - t0), flush=True)

def cards(extra):
    out = []
    for k, v, c in extra:
        if isinstance(v, str): s = "%-8s= '%-8s'" % (k, v)
        elif isinstance(v, float): s = '%-8s= %20.8f' % (k, v)
        else: s = '%-8s= %20d' % (k, v)
        out.append((s + ' / ' + c)[:80])
    return out
def write(path, a, extra):
    a = np.asarray(a, '>f4'); h, wd = a.shape
    cs = ['SIMPLE  =                    T', 'BITPIX  =                  -32', 'NAXIS   =                    2',
          'NAXIS1  = %20d' % wd, 'NAXIS2  = %20d' % h, 'BZERO   =                  0.0', 'BSCALE  =                  1.0'] + cards(extra) + ['END']
    hd = ''.join(c.ljust(80) for c in cs); hd = hd.ljust(((len(hd) + 2879) // 2880) * 2880)
    with open(path, 'wb') as f: f.write(hd.encode('ascii')); f.write(a.tobytes()); f.write(b'\0' * ((-a.nbytes) % 2880))
os.makedirs(D + '/stacks', exist_ok=True)
fn = '%s/stacks/%s_stack_%s_run.fit' % (D, LABEL, RUN)
ex = [('OBJECT', 'NGC 1857', 'Sh2-223 area'), ('INSTRUME', 'ASI533MC', 'ZWO ASI533MC Pro'), ('FILTER', LABEL, 'band in this stack'),
      ('EXPTIME', 180.0, 'sub-exposure s'), ('STACKCNT', int(len(good)), 'frames stacked'), ('LIVETIME', 180.0 * len(good), 'total integration s'),
      ('GAIN', 100, ''), ('XPIXSZ', 3.76, 'um'), ('FOCALLEN', 129.0, 'mm')]
write(fn, stack, ex)
write('%s/stacks/%s_coverage_%s_run.fit' % (D, LABEL, RUN), cnt.astype('float32'), ex)
np.save('%s/frames_used_%s.npy' % (P, LABEL), good)
print('wrote', fn, 'valid frac', float(np.isfinite(stack).mean()), 'median', float(np.nanmedian(stack[::7, ::7])), 'time %.0fs' % (time.time() - t0))
