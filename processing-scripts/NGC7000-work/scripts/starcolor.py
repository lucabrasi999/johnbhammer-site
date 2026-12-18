# white balance the UV/IR stack from its own stars
import numpy as np
from astropy.io import fits
from scipy import ndimage as ndi
d=fits.getdata('proc/uv_gx.fit').astype(np.float32)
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
kR,kB=1.08/rg,0.90/bgv
med=[float(np.median(c)) for c in d]
print('stars',len(F),'median R/G %.3f B/G %.3f  kR %.4f kB %.4f'%(rg,bgv,kR,kB),'medians',med)
W='/Users/USER/NGC7000-work'
open('scripts/09_stars.ssf','w').write(f'''# UV/IR star layer: star-based white balance, gentle asinh stretch, StarNet
requires 1.4.0
set32bits
setext fit
cd {W}/proc
load uv_gx
split uv2R uv2G uv2B
pm "($uv2R$ - {med[0]:.6f}) * {kR:.4f} + 0.001"
save uvwR
pm "($uv2G$ - {med[1]:.6f}) + 0.001"
save uvwG
pm "($uv2B$ - {med[2]:.6f}) * {kB:.4f} + 0.001"
save uvwB
rgbcomp uvwR uvwG uvwB -out=uv_wb
load uv_wb
asinh -human 150 0.001
save uv_str
starnet -nostarmask
save uv_str_starless
pm "max($uv_str$ - $uv_str_starless$, 0)"
save stars
close
''')
