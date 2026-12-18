import numpy as np
from astropy.io import fits
from scipy.ndimage import gaussian_filter
sky={'Ha':0.0011016,'SII':0.0014765}; gain={'Ha':0.27,'SII':0.25}
def mtf(x,lo,m):
    x=np.clip((x-lo)/(1-lo),0,1); return ((m-1)*x)/((2*m-1)*x-m)
n={}
for b,f in (('Ha','proc/Ha_starless.fit'),('SII','proc/SII_starless.fit')):
    d=fits.getdata(f).astype(np.float32); top=np.percentile(d,99.5)
    n[b]=mtf(np.clip((d-sky[b])*gain[b]/(top-sky[b])+0.04,0,1),0.012,0.14)
ds=gaussian_filter(n['SII']-n['Ha'],4)
br=np.maximum(n['Ha'],n['SII']); m=gaussian_filter(br,4)>0.27
print('nebula fraction',m.mean())
print('nSII-nHa percentiles in nebula 5..95:',' '.join('%.3f'%v for v in np.percentile(ds[m],[5,25,50,75,85,90,95,99])))
for lo,hi in ((0.15,0.25),(0.25,0.35),(0.35,0.45),(0.45,0.6),(0.6,0.8),(0.8,1)):
    k=(gaussian_filter(n['Ha'],4)>=lo)&(gaussian_filter(n['Ha'],4)<hi)
    print('Ha %.2f-%.2f: frac %.3f  median nSII-nHa %.3f  p90 %.3f'%(lo,hi,k.mean(),np.median(ds[k]),np.percentile(ds[k],90)))
