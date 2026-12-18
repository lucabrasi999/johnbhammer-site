import numpy as np, cv2
from astropy.io import fits
from scipy.ndimage import median_filter, gaussian_filter
o=fits.getdata('stack_oct.fit').astype(np.float32); a18=np.load('A18_on_oct.npy'); a19=np.load('A19_on_oct.npy')
m=np.load('A18_mask.npy')&np.load('A19_mask.npy')
f=4
def down(x): 
    h,w=x.shape[-2:]; h//=f; w//=f
    return x[..., :h*f,:w*f].reshape(*x.shape[:-2],h,f,w,f).mean((-3,-1))
mv=down(m.astype(np.float32))>0.99
H,W=mv.shape; yy,xx=np.mgrid[0:H,0:W]; X=xx/W; Y=yy/H
D=np.stack([X**i*Y**j for i in range(4) for j in range(4-i)],-1).reshape(-1,10)
tiles=[]
out=[]
for n,s in [('Oct',o),('A19',a19),('A18',a18)]:
    d=down(s); row=[]
    for c in range(3):
        im=median_filter(d[c],size=7); im=gaussian_filter(im,2.0)
        # background: fit on 35th percentile of valid pixels
        v=im[mv]; 
        sel=mv.ravel()&(im.ravel()<=np.percentile(v,40))
        k=np.linalg.lstsq(D[sel],im.ravel()[sel],rcond=None)[0]
        r=(im-(D@k).reshape(im.shape))
        r[~mv]=np.nan; row.append(r)
    out.append(np.array(row))
np.save('/tmp/dust_tiles.npy',np.array(out))
names=['R','G','B']; img_rows=[]
for c in range(3):
    ims=[]
    for si,n in enumerate(['Oct','A19','A18']):
        r=out[si][c]; v=r[mv]; lo,hi=np.percentile(v,2),np.percentile(v,99.3)
        t=np.clip((r-lo)/(hi-lo),0,1); t=np.nan_to_num(t); t=(t*255).astype(np.uint8)
        t=cv2.cvtColor(t,cv2.COLOR_GRAY2BGR); cv2.putText(t,n+' '+names[c],(10,40),cv2.FONT_HERSHEY_SIMPLEX,1.2,(0,255,255),2)
        ims.append(t)
    img_rows.append(np.hstack(ims))
mont=np.vstack(img_rows); print(mont.shape)
cv2.imwrite("%s/Library/CloudStorage/OneDrive-Personal/Astrophotography/NGC 7023/Siril Dec 2026/previews/dust_tiles_oct_a19_a18.png"%__import__('os').path.expanduser('~'),mont)
