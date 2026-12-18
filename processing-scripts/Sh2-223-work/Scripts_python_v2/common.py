import os, sys, glob, numpy as np, cv2
sys.path.insert(0, os.path.expanduser('~/scratch'))
from fits import read_fits, write_fits
W = os.path.expanduser('~/mnt/Sh2-223-work')
ARC = W + '/Archive_v1_mixed_runs_Nov2025'

def hdr(path):
    h = {}; n = 0
    with open(path, 'rb') as f:
        while True:
            blk = f.read(2880); n += 1
            for i in range(0, 2880, 80):
                c = blk[i:i+80].decode('ascii', 'ignore'); k = c[:8].strip()
                if k == 'END': return h, n*2880
                if '=' in c[:10]: h[k] = c[10:].split('/')[0].strip().strip("'").strip()

def raw(path):
    h, off = hdr(path)
    Wd = int(h['NAXIS1']); Ht = int(h['NAXIS2'])
    a = np.fromfile(path, dtype='>i2', count=Wd*Ht, offset=off).reshape(Ht, Wd)
    return (a.astype('int32') + int(float(h.get('BZERO', 0)))).astype('float32'), h

def master(files, sub=None, how='median'):
    st = np.stack([raw(f)[0] for f in files])
    m = np.median(st, 0) if how == 'median' else st.mean(0)
    return m.astype('float32')

def planes(a):
    # RGGB: R (0,0) G1 (0,1) G2 (1,0) B (1,1)
    return a[0::2, 0::2], a[0::2, 1::2], a[1::2, 0::2], a[1::2, 1::2]
