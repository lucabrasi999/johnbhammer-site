# white balance the UV/IR stack from its own stars
import numpy as np
from astropy.io import fits
from scipy import ndimage as ndi
d=fits.getdata('gx/uv_gx.fits').astype(np.float32)
if d.max()>2: d/=65535
lum=d.mean(0)
bg=np.median(lum); mad=1.4826*np.median(np.abs(lum-bg))
peaks=(lum==ndi.maximum_filter(lum,9))&(lum>bg+40*mad)&(d.max(0)<0.7)
ys,xs=np.where(peaks)
yy,xx=np.mgrid[-10:11,-10:11]; rr=np.hypot(yy,xx); ap=rr<=4; an=(rr>=7)&(rr<=10)
F=[]
for y,x in zip(ys,xs):
    if y<11 or x<11 or y>d.shape[1]-12 or x>d.shape[2]-12: continue
    c=d[:,y-10:y+11,x-10:x+11]
    F.append([(p[ap]-np.median(p[an])).sum() for p in c])
F=np.array(F); F=F[(F>0).all(1)]
rg=np.median(F[:,0]/F[:,1]); bgv=np.median(F[:,2]/F[:,1])
print('stars',len(F),'median R/G %.3f B/G %.3f'%(rg,bgv))
kR,kB=1.08/rg,0.90/bgv
print('kR %.4f kB %.4f'%(kR,kB))
open('align/uvwb.txt','w').write('%.4f %.4f\n'%(kR,kB))
print('channel medians',[float(np.median(c)) for c in d])
