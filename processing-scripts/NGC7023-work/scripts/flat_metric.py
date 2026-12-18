import os, glob, numpy as np
from astropy.io import fits
from scipy import ndimage
T=os.path.expanduser('~/NGC7023-work/test')
def blockmed(a,b=8):
    h,w=a.shape; h-=h%b; w-=w%b
    return np.median(a[:h,:w].reshape(h//b,b,w//b,b).swapaxes(1,2).reshape(h//b,w//b,b*b),axis=2)
res={}
for f in sorted(glob.glob(T+'/test_*_*.fit')):
    n,v=os.path.basename(f)[5:-4].split('_')
    d=fits.getdata(f).astype(np.float32)
    out=[]
    for c in range(3):
        g=blockmed(d[c]); g=g/np.median(g)
        dog=ndimage.gaussian_filter(g,2)-ndimage.gaussian_filter(g,20)
        core=dog[25:-25,25:-25]
        mad=1.4826*np.median(np.abs(core-np.median(core)))
        out.append(mad*1000)
    res[(n,v)]=out
    print(f'{n} flat={v:4s}  residual dust/vignetting rms (per mille) R {out[0]:.2f} G {out[1]:.2f} B {out[2]:.2f}')
