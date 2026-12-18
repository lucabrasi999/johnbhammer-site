import os, numpy as np
from astropy.io import fits
W0=os.path.expanduser('~/NGC7023-work')
d=np.load(W0+'/comb_linear.npy')
CLIP=0.20
d=np.clip(d,None,CLIP)            # saturated cores flat-topped at the same raw level in all channels
ped=0.002
fits.writeto(W0+'/fin/comb_ped.fit',(np.clip(d+ped,0,None)).astype(np.float32),overwrite=True)
print('written', d.shape, 'frac clipped px', float((d>=CLIP).mean()))
