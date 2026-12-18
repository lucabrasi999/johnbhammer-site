import glob,os,sys,numpy as np
from PIL import Image,ImageDraw
exec(open(os.path.expanduser('~/mnt/Veil-work/scripts/flats.py')).read().split('for d in sys.argv')[0])
groups=[('Oct 10-01 g25 33ms','October 6/Flats/Flat_33.3ms*'),('Oct 10-05 g50 8ms','October 6/Flats/Flat_8.3ms*'),
 ('Aug 22 217ms','UVIR/Flats/Flat_216.7ms*'),('Aug 22 283ms','UVIR/Flats/Flat_283.3ms*'),('Aug 30 25ms','UVIR/Flats/Flat_25.0ms*'),('Aug 30 17ms','UVIR/Flats/Flat_16.7ms*')]
tiles=[];norm={}
for name,pat in groups:
    s=None;n=0
    for p in glob.glob(pat+'.fit'):
        h,a=read(p); g=(a[::2,1::2]+a[1::2,::2])/2-2796
        g/=np.median(g[600:900,600:900]); s=g if s is None else s+g; n+=1
    m=s/n; m=m[:1504//8*8,:1504//8*8].reshape(188,8,188,8).mean((1,3)); norm[name]=m
    c=[m[2:10,2:10].mean(),m[2:10,-10:-2].mean(),m[-10:-2,2:10].mean(),m[-10:-2,-10:-2].mean()]
    print(name,n,'corners',' '.join('%.3f'%v for v in c))
    im=Image.fromarray((np.clip((m-0.6)/0.45,0,1)*255).astype(np.uint8)).resize((376,376),Image.NEAREST).convert('RGB')
    ImageDraw.Draw(im).text((8,8),name,fill=(255,255,0)); tiles.append(im)
W=Image.new('RGB',(376*3,376*2))
for i,t in enumerate(tiles): W.paste(t,((i%3)*376,(i//3)*376))
W.save(os.path.expanduser('~/mnt/Veil-work/previews/flats.png'))
