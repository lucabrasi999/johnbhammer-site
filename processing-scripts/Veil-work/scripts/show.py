# usage: show.py out.jpg width file1 [...]  : display already-stretched images as they are (top-down)
import sys,os,numpy as np
from astropy.io import fits
from PIL import Image,ImageDraw
out,W=sys.argv[1],int(sys.argv[2]); tiles=[]
for p in sys.argv[3:]:
    crop=None
    if '@' in p: p,c=p.split('@'); crop=[int(v) for v in c.split(',')]
    d=fits.getdata(p).astype(np.float32)
    if d.max()>2: d/=65535
    if d.ndim==2: d=np.stack([d,d,d])
    im=Image.fromarray((np.clip(np.moveaxis(d,0,2),0,1)[::-1]*255+0.5).astype(np.uint8))
    if crop: x,y,w,h=crop; im=im.crop((x,y,x+w,y+h))
    if im.width!=W: im=im.resize((W,int(im.height*W/im.width)),Image.LANCZOS)
    ImageDraw.Draw(im).text((8,8),os.path.basename(p),fill=(255,255,0)); tiles.append(im)
cols=min(len(tiles),2); rows=(len(tiles)+cols-1)//cols
w,h=tiles[0].size; M=Image.new('RGB',(w*cols,h*rows))
for i,t in enumerate(tiles): M.paste(t,((i%cols)*w,(i//cols)*h))
M.save(out,quality=92)
