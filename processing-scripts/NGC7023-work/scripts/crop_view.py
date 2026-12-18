import sys, numpy as np, cv2, os
from astropy.io import fits
# usage: crop_view.py out.png k x0 y0 w h file1 [file2 ...]   (FITS or npy, 3xHxW linear, row0 = bottom for FITS; crop given in display coords from the top-left of the October frame)
out,k,x0,y0,w,h=sys.argv[1],float(sys.argv[2]),*map(int,sys.argv[3:7]); files=sys.argv[7:]
tiles=[]
for f in files:
    d=fits.getdata(f) if f.endswith('.fit') else np.load(f)
    H=d.shape[1]
    c=d[:,H-y0-h:H-y0,x0:x0+w].astype(np.float32)[:,::-1,:]
    bk=np.percentile(c[1],20); c=np.clip(c-bk,0,None)
    hi=np.percentile(c[1],99.8)
    c=np.arcsinh(c/hi*k)/np.arcsinh(k)
    tiles.append(np.clip(c,0,1).transpose(1,2,0)[:,:,::-1])
cv2.imwrite(out,(np.hstack(tiles)*255).astype(np.uint8))
