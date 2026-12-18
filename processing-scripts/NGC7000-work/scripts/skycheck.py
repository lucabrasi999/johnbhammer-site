import numpy as np
from astropy.io import fits
from scipy.ndimage import gaussian_filter
from PIL import Image, ImageDraw
tiles=[]
for b in ['Ha','SII','OIII_all']:
    d=fits.getdata(f'proc/{b}_starless.fit').astype(np.float32)
    s=gaussian_filter(d,16)[40:-40,40:-40]
    p=np.percentile(s,[1,5,10,20,30,50,75,95])
    print(b,'median(raw) %.6f'%np.median(d),'p99.5 %.6f'%np.percentile(d,99.5),'smoothed p1,5,10,20,30,50,75,95:',' '.join('%.6f'%v for v in p))
    sm=d[:2916//4*4,:2916//4*4].reshape(729,4,729,4).mean((1,3))
    lo,hi=np.percentile(sm,0.3),np.percentile(sm,99.6)
    x=np.clip((sm-lo)/(hi-lo),0,1); x=np.arcsinh(6*x)/np.arcsinh(6)
    im=Image.fromarray((x*255).astype(np.uint8))   # stored bottom-up = north up after mirrorx
    ImageDraw.Draw(im).text((6,6),b,fill=255); tiles.append(im)
M=Image.new('L',(729*3,729))
for i,t in enumerate(tiles): M.paste(t,(i*729,0))
M.save('previews/starless_linear.jpg',quality=90)
