# find the largest rectangle covered by every night and by the UV/IR stack
import numpy as np, os, glob
from scipy import ndimage as ndi
from astropy.io import fits
def load(p): return fits.getdata(p)
cov=None
for b in ['Ha','SII','OIII_Aug','OIII_Oct']:
    fs=sorted(x for x in os.listdir('all/sel_'+b) if x.endswith('.fit'))
    for f in fs[::6]+fs[-1:]:
        real='all/'+os.path.basename(os.readlink('all/sel_%s/%s'%(b,f)))
        d=load(real)
        m=~ndi.binary_opening(np.asarray(d)[::4,::4]<=0,np.ones((3,3)))
        cov=m if cov is None else cov&m
    print(b,'cum coverage %.3f'%cov.mean())
for c in 'RGB':
    cov&=~ndi.binary_opening(np.asarray(load('align/uv%s_al.fit'%c))[::4,::4]<=0,np.ones((3,3)))
print('with uvir %.3f'%cov.mean())
np.save('align/cov.npy',cov)
# largest all-True rectangle (histogram method)
H,W=cov.shape; h=np.zeros(W,int); best=(0,0,0,0,0)
for y in range(H):
    h=np.where(cov[y],h+1,0); st=[]
    for x in range(W+1):
        cur=h[x] if x<W else 0; start=x
        while st and st[-1][1]>=cur:
            s,hh=st.pop()
            if hh*(x-s)>best[0]: best=(hh*(x-s),s,y-hh+1,x-s,hh)
            start=s
        st.append((start,cur))
_,x,y,w,hh=best
print('rect (array coords) x',x*4+8,'y',y*4+8,'w',w*4-16,'h',hh*4-16)
