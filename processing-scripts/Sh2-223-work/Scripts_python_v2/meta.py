from common import *
def load_meta(run):
    P = W + '/' + run + '/process/meta'
    fs = sorted(glob.glob(P + '/*.npz')); rows = []
    for f in fs:
        z = np.load(f, allow_pickle=True); d = {k: z[k] for k in z.files}
        rows.append(d)
    return rows
def table(run):
    rows = load_meta(run); n = len(rows)
    ok = np.array([bool(r['ok']) for r in rows])
    flux = np.stack([r['flux'] if bool(r['ok']) else np.full(300, np.nan, 'float32') for r in rows])
    # per-star reference flux = median over ok frames; transparency = median ratio
    ref = np.nanmedian(flux[ok], 0)
    good = np.isfinite(ref) & (ref > 0)
    ratio = flux[:, good] / ref[good]
    tr = np.nanmedian(ratio, 1)
    return rows, ok, tr
if __name__ == '__main__':
    import sys
    for run in ('SII-OIII', 'Ha-OIII'):
        rows, ok, tr = table(run)
        print('==', run, len(rows), 'frames; aligned', ok.sum())
        print('idx  name        bgO  noiseO bgR  noiseR  nstars nmatch  rms  fwhm  trans')
        for r, t in zip(rows, tr):
            nm = int(r['nmatch']) if bool(r['ok']) else 0
            print('%3d %s %6.0f %5.1f %5.0f %5.1f %4d %4d %5.2f %4.1f %5.2f' % (int(r['idx']), str(r['name'])[-17:-4], r['bgO'], r.get('noiseO', np.nan), r['bgR'], r.get('noiseR', np.nan), int(r['nstars']), nm, r.get('rms', np.nan), r.get('fwhm', np.nan), t))
