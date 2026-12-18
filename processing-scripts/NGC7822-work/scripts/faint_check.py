import numpy as np, cv2, sys
from astropy.io import fits
src='fin_A/starless_dn.fits'
d=fits.getdata(src).astype(np.float32)
print('shape',d.shape,'medians',[round(float(np.median(c)),6) for c in d])
d=d[:,::-1,:]
f=6
C,H,W=d.shape
H2,W2=H//f,W//f
b=d[:,:H2*f,:W2*f].reshape(C,H2,f,W2,f).mean(axis=(2,4))
b=np.stack([cv2.GaussianBlur(c,(0,0),2.0) for c in b])
def stretch(x,lo_p=2,hi_p=99.7,a=8):
    lo=np.percentile(x,lo_p); hi=np.percentile(x,hi_p)
    y=np.clip((x-lo)/(hi-lo),0,1)
    return np.arcsinh(a*y)/np.arcsinh(a)
rgb=np.stack([stretch(b[i]) for i in range(3)],axis=-1)
out=(rgb[...,::-1]*255).astype(np.uint8)
cv2.imwrite('/Users/USER/Library/CloudStorage/OneDrive-Personal/_to_delete/NGC 7822 previews/faint_check_color.jpg',out,[cv2.IMWRITE_JPEG_QUALITY,90])
r=(stretch(b[0])*255).astype(np.uint8)
cv2.imwrite('/Users/USER/Library/CloudStorage/OneDrive-Personal/_to_delete/NGC 7822 previews/faint_check_red.jpg',r,[cv2.IMWRITE_JPEG_QUALITY,90])
print('done',out.shape)
