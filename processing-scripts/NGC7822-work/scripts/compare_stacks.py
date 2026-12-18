import numpy as np, os
from astropy.io import fits
from scipy import ndimage
W=os.path.expanduser('~/NGC7822-work')
res={}
for v in 'AB':
    d=fits.getdata(f'{W}/fin_{v}/comb_ped.fit').astype(np.float32)-0.002
    g=d[1]; H,Wd=g.shape
    sm=ndimage.gaussian_filter(g,1.0)
    # sky noise: high-pass MAD over the darkest 30% of 64x64 blocks (stars and nebula excluded by the median-of-blocks rule)
    hp=g-ndimage.gaussian_filter(g,4)
    bl=[(hp[y:y+64,x:x+64], np.median(g[y:y+64,x:x+64])) for y in range(0,H-64,64) for x in range(0,Wd-64,64)]
    lv=np.array([b[1] for b in bl]); thr=np.percentile(lv,30)
    sig=[1.4826*np.median(np.abs(b[0]-np.median(b[0]))) for b in bl if b[1]<=thr]
    noise=np.median(sig)
    # star profile: isolated peaks, flux-weighted FWHM from second moments after local bg removal
    pk=(sm==ndimage.maximum_filter(sm,15))&(sm>np.percentile(sm,99.97))
    ys,xs=np.nonzero(pk); fw=[];pkv=[]
    for y,x in zip(ys,xs):
        if 14<y<H-14 and 14<x<Wd-14:
            c=g[y-10:y+11,x-10:x+11]; c=c-np.percentile(c,20)
            if c.max()>0.7: continue    # skip saturated cores
            ring=np.hypot(*np.mgrid[-10:11,-10:11])
            m=np.clip(c,0,None)*(ring<8); s=m.sum()
            if s<=0: continue
            yy,xx=np.mgrid[-10:11,-10:11]; cx=(m*xx).sum()/s; cy=(m*yy).sum()/s
            var_=(m*((xx-cx)**2+(yy-cy)**2)).sum()/s
            fw.append(2.355*np.sqrt(var_/2)); pkv.append(c.max())
    nstars=int(((sm==ndimage.maximum_filter(sm,9))&(sm>8*noise)).sum())
    # nebula brightness (the bright red region lower right) and left filament, using the red channel
    r=ndimage.gaussian_filter(d[0],6)
    neb=np.percentile(r[int(.55*H):int(.9*H),int(.62*Wd):int(.9*Wd)],90)
    res[v]=dict(noise=noise,fwhm=np.median(fw),nfw=len(fw),neb=neb,nstars=nstars,sky=np.median(g[::8,::8]),
                snr_neb=neb/noise)
    print(v,{k:(round(float(x),6) if isinstance(x,float) else x) for k,x in res[v].items()})
a,b=res['A'],res['B']
print('noise A/B %.3f   (lower is better)'%(a['noise']/b['noise']))
print('star FWHM A/B %.3f (green channel, px)'%(a['fwhm']/b['fwhm']))
print('nebula signal A/B %.3f'%(a['neb']/b['neb']))
print('nebula SNR A/B %.3f'%(a['snr_neb']/b['snr_neb']))
print('faint-star count (>8 sigma peaks) A/B %.3f'%(a['nstars']/b['nstars']))
