import numpy as np, cv2
from astropy.io import fits
a=fits.getdata('stack_A.fit').astype(np.float32)
b=fits.getdata('fin_A/comb_ped.fit').astype(np.float32)
s=fits.getdata('fin_A/starless_dn.fits').astype(np.float32)
print('shapes',a.shape,b.shape,s.shape)
f=16
def binm(x):
    C,H,W=x.shape; H2,W2=H//f,W//f
    return x[:,:H2*f,:W2*f].reshape(C,H2,f,W2,f).mean(axis=(2,4))
A,B,S=binm(a),binm(b),binm(s)
diff=A-B
for i,n in enumerate('RGB'):
    d=diff[i]; ss=S[i]
    print(n,'removed model: p1 %.5f median %.5f p99 %.5f range(p1-p99) %.5f'%(np.percentile(d,1),np.median(d),np.percentile(d,99),np.percentile(d,99)-np.percentile(d,1)))
    print(n,'starless 6x-binned-like: p2 %.5f median %.5f p50-p2 %.5f p99.7 %.5f'%(np.percentile(ss,2),np.median(ss),np.median(ss)-np.percentile(ss,2),np.percentile(ss,99.7)))
# how much of removed model is large-scale structure matching faint cloud structure? correlation of red removed model vs red starless (flipped rows irrelevant, same orientation)
r=np.corrcoef(diff[0].ravel(),S[0].ravel())[0,1]
print('corr(removed R model, starless R)=%.3f'%r)
