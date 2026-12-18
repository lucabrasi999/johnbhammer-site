import numpy as np
from astropy.io import fits
from PIL import Image, ImageDraw
def mtf(x,m): return (m-1)*x/((2*m-1)*x-m)
def params(a):
    med=np.median(a); mad=1.4826*np.median(np.abs(a-med)); c=max(med-2.0*mad,0)
    hi=np.percentile(a,99.5)
    mm=(med-c)/(hi-c); return c,hi,mtf(np.clip(mm,1e-4,0.9),0.18)
def st(a,p):
    c,hi,m=p; return mtf(np.clip((a-c)/(hi-c),0,1),m)
def small(p,f=5):
    d=fits.getdata(p).astype(np.float32)
    h,w=d.shape[0]//f*f,d.shape[1]//f*f
    return d[:h,:w].reshape(h//f,f,w//f,f).mean((1,3))
rows=[]
for b in ['Ha','SII','OIII_all']:
    o=small(f'proc/{b}.fit'); g=small(f'gx/{b}_gx.fits'); bg=small(f'gx/{b}_gx_background.fits')
    p=params(o)
    tiles=[st(o,p), st(bg,p), st(g,params(g))]
    im=Image.fromarray((np.hstack(tiles)[::-1]*255).astype(np.uint8))
    ImageDraw.Draw(im).text((6,6),f'{b}: stacked | GraXpert model (same stretch) | after',fill=255)
    rows.append(im)
    print(b,'orig median %.6f p99.5 %.6f'%(np.median(o),np.percentile(o,99.5)),'model min/med/max %.6f %.6f %.6f'%(bg.min(),np.median(bg),bg.max()),'after min-pct %.6f med %.6f'%(np.percentile(g,0.5),np.median(g)))
M=Image.new('L',(rows[0].width,sum(r.height for r in rows)))
y=0
for r in rows: M.paste(r,(0,y)); y+=r.height
M.save('previews/gx_check.jpg',quality=88); print(M.size)
