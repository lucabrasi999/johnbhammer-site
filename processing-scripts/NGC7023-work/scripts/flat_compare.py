import os, numpy as np, rawpy
from scipy import ndimage
root = os.path.expanduser('~/Library/CloudStorage/OneDrive-Personal/Astrophotography/NGC 7023')
sets = {
 'A18 0.1s':   ('August 18/Flats', range(7844,7864)),
 'A19 0.008s': ('August 19/Flats', range(8249,8270)),
 'O18 9s':     ('October 19/Flats', range(8480,8510)),
 'N7 9s':      ('October 19/Flats', range(9049,9079)),
 'N7 1s':      ('October 19/Flats', range(9081,9112)),
 'O22 0.04s':  ('October 22/Flats', range(8620,8630)),
 'O23 0.025s': ('October 23/Flats', range(8777,8793)),
 'O24 1s':     ('October 24/Flats', range(8930,8945)),
}
def planeG(p):
    with rawpy.imread(p) as r:
        im=r.raw_image_visible.astype(np.float32)-2048; col=r.raw_colors_visible
        # green pixels only: average the two green positions into a half-res plane
        g=np.zeros((im.shape[0]//2,im.shape[1]//2),np.float32)
        h,w=g.shape; im=im[:2*h,:2*w]; col=col[:2*h,:2*w]
        a=im[0::2,0::2]; b=im[1::2,1::2]; ca=col[0::2,0::2]; cb=col[1::2,1::2]
        # RGGB-ish pattern [[3,2],[0,1]]: greens at (0,0) and (1,1)
        return 0.5*(a+b)
masters={}
for name,(d,rng) in sets.items():
    acc=None; n=0
    for k in rng:
        p=os.path.join(root,d,f'IMG_{k}.CR2')
        if not os.path.exists(p): continue
        g=planeG(p); g=ndimage.uniform_filter(g,4)[::4,::4]   # bin 4 on the half-res plane (8x total)
        if g.mean()<0.35*0: continue
        g=g/np.median(g); acc=g if acc is None else acc+g; n+=1
    m=acc/n; masters[name]=m
    print(name,'frames',n,'shape',m.shape,flush=True)
def hp(m, s=25):
    return np.log(m/ndimage.gaussian_filter(m,s))
H={k:hp(v) for k,v in masters.items()}
names=list(H)
print('\ncorrelation of dust pattern (high-pass of master flats):')
print(' '*11+' '.join(f'{n[:9]:>9}' for n in names))
for a in names:
    row=[]
    for b in names:
        x=H[a][20:-20,20:-20].ravel(); y=H[b][20:-20,20:-20].ravel()
        row.append(np.corrcoef(x,y)[0,1])
    print(f'{a[:10]:>10} '+' '.join(f'{v:9.2f}' for v in row))
print('\nhigh-pass rms (dust contrast):', {k:round(float(H[k][20:-20,20:-20].std()),4) for k in names})
np.savez(os.path.expanduser('~/NGC7023-work/flat_masters_small.npz'), **{k.replace(' ','_'):v for k,v in masters.items()})
