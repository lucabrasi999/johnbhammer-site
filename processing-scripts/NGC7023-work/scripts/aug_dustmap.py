import numpy as np
from astropy.io import fits
from scipy.ndimage import gaussian_filter, binary_erosion
o=fits.getdata('stack_oct.fit').astype(np.float32); a18=np.load('A18_on_oct.npy'); a19=np.load('A19_on_oct.npy')
v=binary_erosion(np.load('A18_mask.npy')&np.load('A19_mask.npy'),iterations=150)
H,W=o.shape[1:]; B=128; nby,nbx=H//B,W//B
def bl(x): return np.array([[np.median(x[j*B:(j+1)*B,i*B:(i+1)*B]) for i in range(nbx)] for j in range(nby)])
ok=np.array([[v[j*B:(j+1)*B,i*B:(i+1)*B].mean()>0.99 for i in range(nbx)] for j in range(nby)])
by,bx=np.mgrid[0:nby,0:nbx]
far=np.hypot(bx*B+B/2-2637,by*B+B/2-1639)>750; use=ok&far
def plane(m):
    D=np.stack([np.ones(use.sum()),bx[use]/nbx,by[use]/nby,(bx[use]/nbx)**2,(by[use]/nby)**2,(bx[use]*by[use])/(nbx*nby)],1)
    c=np.linalg.lstsq(D,m[use],rcond=None)[0]; return m[use]-D@c
def sm(m):  # smooth with masked normalisation
    w=use.astype(float); return gaussian_filter(np.where(use,m,0),1.5)/np.maximum(gaussian_filter(w,1.5),1e-3)
names=['R','G','B']
ob=np.array([bl(o[c]) for c in range(3)]); 
for n,s in [('A19',a19),('A18',a18)]:
    sb=np.array([bl(s[c]) for c in range(3)])
    for c in range(3):
        x=plane(sm(ob[c])); y=plane(sm(sb[c]))
        # use only (second order) plane-removed residual maps at ~200 px scale
        r=np.corrcoef(x,y)[0,1]; slope=np.polyfit(x,y,1)[0]
        print(f'{n} vs Oct channel {names[c]}: corr {r:+.2f}  slope {slope:+.2f}  (Oct dust rms {x.std()*1e5:.1f}e-5, {n} rms {y.std()*1e5:.1f}e-5)')
