import numpy as np
from astropy.io import fits
from scipy.ndimage import gaussian_filter, uniform_filter
oct_=fits.getdata('stack_oct.fit').astype(np.float32)
a18=np.load('A18_on_oct.npy'); a19=np.load('A19_on_oct.npy')
m18=np.load('A18_mask.npy'); m19=np.load('A19_mask.npy')
H,W=oct_.shape[1:]
hours={'Oct':56212/3600,'A19':14352/3600,'A18':7854/3600}
stacks={'Oct':oct_,'A19':a19,'A18':a18}
# valid area: inside both Aug masks, 150 px from edges, eroded
from scipy.ndimage import binary_erosion
valid=binary_erosion(m18&m19,iterations=150)
yy,xx=np.mgrid[0:H,0:W]
B=128
nby,nbx=H//B,W//B
def blocks(x):
    return np.array([[np.median(x[j*B:(j+1)*B,i*B:(i+1)*B]) for i in range(nbx)] for j in range(nby)])
vb=np.array([[valid[j*B:(j+1)*B,i*B:(i+1)*B].mean()>0.99 for i in range(nbx)] for j in range(nby)])
cx,cy=2637,1639
by,bx=np.mgrid[0:nby,0:nbx]; bcx=bx*B+B/2; bcy=by*B+B/2
far=np.hypot(bcx-cx,bcy-cy)>750
use=vb&far
print('blocks used',use.sum())
def excess(bm):
    # 3rd order poly through 35th percentile blocks
    X=np.stack([bx[use],by[use]],1).astype(float); v=bm[use]
    def design(x,y): 
        x=x/nbx; y=y/nby
        return np.stack([x**i*y**j for i in range(4) for j in range(4-i)],1)
    D=design(X[:,0],X[:,1]); sel=v<=np.percentile(v,35)
    c=np.linalg.lstsq(D[sel],v[sel],rcond=None)[0]
    return bm-(design(bx.ravel().astype(float),by.ravel().astype(float))@c).reshape(bm.shape)
ex={}
for n,s in stacks.items():
    ex[n]=np.array([excess(blocks(s[c])) for c in range(3)])
# dust map from Oct only, heavily smoothed
oct_sum=ex['Oct'].sum(0)
sm=gaussian_filter(np.where(use,oct_sum,np.nan_to_num(np.nanmedian(oct_sum[use]))),2.5)
q75,q25=np.percentile(sm[use],75),np.percentile(sm[use],25)
dust=use&(sm>=q75); floor=use&(sm<=q25)
print('dust blocks',dust.sum(),'floor blocks',floor.sum())
def hp_noise(x,mask):
    d=x-gaussian_filter(x,2.0)
    d=d[mask]
    return 1.4826*np.median(np.abs(d-np.median(d)))/np.sqrt(1+1/(4*np.pi*2.0**2)*0+0.0)  # high-pass attenuates slightly; same for all
res={}
for n,s in stacks.items():
    sig=[];noi=[]
    for c in range(3):
        sg=ex[n][c][dust].mean()-ex[n][c][floor].mean(); sig.append(sg)
        noi.append(hp_noise(s[c],valid))
    sig=np.array(sig);noi=np.array(noi)
    # luminance = R+G+B
    L_sig=sig.sum(); L_noi=np.sqrt((noi**2).sum())   # channel noise independent
    res[n]=(sig,noi,L_sig,L_noi)
    print(f'{n}: hours {hours[n]:.2f}  dust signal RGB {np.round(sig*1e5,2)} e-5  pixel noise RGB {np.round(noi*1e5,2)} e-5')
    print(f'    dust SNR/pixel R,G,B {np.round(sig/noi,3)}  L {L_sig/L_noi:.3f}   per sqrt(hour): R,G,B {np.round(sig/noi/np.sqrt(hours[n]),3)} L {L_sig/L_noi/np.sqrt(hours[n]):.3f}')
# ratios to Oct, per sqrt hour
for n in ['A19','A18']:
    r=(res[n][2]/res[n][3]/np.sqrt(hours[n]))/(res['Oct'][2]/res['Oct'][3]/np.sqrt(hours['Oct']))
    print(f'{n} dust L SNR per sqrt-hour relative to Oct: {r:.2f}')
# also noise per sqrt hour (sky-limited efficiency) per channel, normalised by sky level (relative)
for n,s in stacks.items():
    sky=[np.median(s[c][valid][::97]) for c in range(3)]
    print(n,'sky median RGB',np.round(sky,5),' noise*sqrt(h)/sky',np.round(np.array(res[n][1])*np.sqrt(hours[n])/np.array(sky),4))
