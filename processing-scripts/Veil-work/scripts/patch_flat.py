# Remove the star captured in the 22 Aug twilight flats (small bright spot)
import numpy as np
from astropy.io import fits
from scipy import ndimage as ndi
h=fits.open('aug/cal/master_flat_n1_raw.fit'); d=h[0].data.astype(np.float32); hdr=h[0].header
planes=[d[i::2,j::2] for i in (0,1) for j in (0,1)]
g=(planes[1]+planes[2])/2
sm=ndi.median_filter(g[::4,::4],size=25)
sm=ndi.zoom(sm,4,order=1)[:g.shape[0],:g.shape[1]]
ratio=ndi.uniform_filter(g/sm,5)
lab,n=ndi.label(ratio>1.012)
sizes=ndi.sum(np.ones_like(g),lab,range(1,n+1))
keep=[i+1 for i,s in enumerate(sizes) if s>60]
for i in keep:
    cy,cx=ndi.center_of_mass(lab==i); print('spot at plane x=%d y=%d size=%d peak=%.3f'%(cx,cy,sizes[i-1],ratio[lab==i].max()))
if len(keep)==1:
    m=ndi.binary_dilation(lab==keep[0],iterations=10)
    ys,xs=np.where(m); y0,y1,x0,x1=ys.min()-25,ys.max()+26,xs.min()-25,xs.max()+26
    for p in planes:
        sub=p[y0:y1,x0:x1]; msk=m[y0:y1,x0:x1]
        yy,xx=np.mgrid[0:sub.shape[0],0:sub.shape[1]]
        A=np.c_[np.ones(yy.size),xx.ravel(),yy.ravel(),xx.ravel()**2,(xx*yy).ravel(),yy.ravel()**2]
        ok=~msk.ravel(); c=np.linalg.lstsq(A[ok],sub.ravel()[ok],rcond=None)[0]
        sub[msk]=(A@c).reshape(sub.shape)[msk]
    fits.writeto('aug/cal/master_flat_n1.fit',d,hdr,overwrite=True); print('patched')
