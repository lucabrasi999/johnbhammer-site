from common import *
import sep
def detect(img, thresh=5.0, minarea=5, maxn=600):
    img = np.ascontiguousarray(img, dtype='float32')
    bkg = sep.Background(img, bw=64, bh=64, fw=3, fh=3)
    d = img - bkg.back()
    o = sep.extract(d, thresh, err=bkg.globalrms, minarea=minarea)
    o = o[(o['flag'] == 0) & (o['npix'] < 400) & (o['peak'] < 0.9*img.max())]
    # reject elongated
    ok = (o['a'] / np.maximum(o['b'], 1e-3)) < 1.6
    o = o[ok]
    idx = np.argsort(-o['flux'])[:maxn]
    return o[idx], bkg
