# usage: preview.py out.png size file1 [file2 ...]   (auto-stretched montage)
import sys,os,numpy as np
from astropy.io import fits
from PIL import Image,ImageDraw
def mtf(x,m): return (m-1)*x/((2*m-1)*x-m)
def stretch(a,target=0.2,k=2.8):
    med=np.median(a); mad=1.4826*np.median(np.abs(a-med))
    c=max(med-k*mad,0); x=np.clip((a-c)/(1-c),0,1)
    mm=(med-c)/(1-c); m=mtf(mm,target); return mtf(x,m)
out,size=sys.argv[1],int(sys.argv[2]); tiles=[]
for p in sys.argv[3:]:
    d=fits.getdata(p).astype(np.float32)
    if d.max()>2: d=d/65535
    if d.ndim==2: d=d[None]
    f=max(1,d.shape[1]//size)
    h,w=d.shape[1]//f*f,d.shape[2]//f*f
    d=d[:,:h,:w].reshape(d.shape[0],h//f,f,w//f,f).mean((2,4))
    s=[stretch(c) for c in d]
    if len(s)==1: s=s*3
    im=Image.fromarray((np.dstack(s[:3])[::-1]*255).astype(np.uint8))
    ImageDraw.Draw(im).text((8,8),os.path.basename(p),fill=(255,255,0)); tiles.append(im)
n=len(tiles); cols=min(n,2 if n<=4 else 3); rows=(n+cols-1)//cols
W,H=tiles[0].size; M=Image.new('RGB',(W*cols,H*rows))
for i,t in enumerate(tiles): M.paste(t,((i%cols)*W,(i//cols)*H))
M.save(out,quality=92)
