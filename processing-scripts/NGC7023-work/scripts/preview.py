import sys, numpy as np
from astropy.io import fits
import cv2
src, dst = sys.argv[1], sys.argv[2]
d = fits.getdata(src).astype(np.float32)   # (3,H,W)
if d.ndim==2: d=np.stack([d]*3)
d = d[:, ::-1, :]  # FITS bottom-up -> top-down
H,W = d.shape[1:]
s = 1800/max(H,W)
sm = np.stack([cv2.resize(c,(int(W*s),int(H*s)),interpolation=cv2.INTER_AREA) for c in d])
out=[]
for c in sm:
    bk=np.percentile(c,5); c=c-bk
    hi=np.percentile(c,99.7); c=np.clip(c/hi,0,None)
    out.append(np.arcsinh(c*30)/np.arcsinh(30))
im=np.clip(np.stack(out,-1),0,1)
cv2.imwrite(dst,(im[:,:,::-1]*255).astype(np.uint8))
print(src, d.shape, 'median per channel', [float(np.median(c)) for c in d], 'max', [float(c.max()) for c in d])
