import numpy as np, cv2, os
from astropy.io import fits
W0=os.path.expanduser('~/NGC7023-work')
D=os.path.expanduser('~/Library/CloudStorage/OneDrive-Personal/Astrophotography/NGC 7023/Siril Dec 2026/previews')
o=fits.getdata(W0+'/stack_oct.fit').astype(np.float32)
a18=np.load(W0+'/A18_on_oct.npy'); a19=np.load(W0+'/A19_on_oct.npy')
y0,x0,h,w=1500,2000,450,700
tiles=[]
for im in (o,a18,a19):
    c=im[:,y0:y0+h,x0:x0+w].copy()
    bk=np.median(c.reshape(3,-1),axis=1)[:,None,None]
    c=c-bk; c=c/np.percentile(c[1],99.5)
    c=np.clip(np.arcsinh(np.clip(c,0,None)*25)/np.arcsinh(25),0,1)
    tiles.append(c[:,::-1,:].transpose(1,2,0)[:,:,::-1])
cv2.imwrite(D+'/crop_oct_A18_A19.png',(np.hstack(tiles)*255).astype(np.uint8))
