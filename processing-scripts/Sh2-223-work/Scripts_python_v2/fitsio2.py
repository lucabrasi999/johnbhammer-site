import numpy as np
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
