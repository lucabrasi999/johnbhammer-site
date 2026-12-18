import os, sys, collections, struct
import numpy as np, rawpy
root = os.path.expanduser('~/Library/CloudStorage/OneDrive-Personal/Astrophotography/NGC 7023')
def exif(p):
    with open(p,'rb') as f:
        h=f.read(8); bo='<'
        def rd(off,n): f.seek(off); return f.read(n)
        n=struct.unpack('<H',rd(struct.unpack('<I',h[4:8])[0],2))[0]
        f.seek(struct.unpack('<I',h[4:8])[0]+2); tags={}
        for _ in range(n):
            tag,typ,cnt,v=struct.unpack('<HHI4s',f.read(12)); tags[tag]=(typ,cnt,v)
        ex=struct.unpack('<I',tags[0x8769][2])[0]; f.seek(ex); n=struct.unpack('<H',f.read(2))[0]; t={}
        for _ in range(n):
            tag,typ,cnt,v=struct.unpack('<HHI4s',f.read(12)); t[tag]=(typ,cnt,v)
        f.seek(struct.unpack('<I',t[0x829A][2])[0]); a,b=struct.unpack('<II',f.read(8))
        iso=struct.unpack('<H',t[0x8827][2][:2])[0]
        return a/b, iso
for d in ['August 18','August 19','October 19','October 22','October 23','October 24']:
    for t in ['Bias','Darks','Flats']:
        fd=os.path.join(root,d,t)
        fs=sorted(x for x in os.listdir(fd) if x.lower().endswith('.cr2'))
        exps=collections.Counter(); means=[]
        for x in fs:
            p=os.path.join(fd,x); e,iso=exif(p); exps[(round(e,5),iso)]+=1
            with rawpy.imread(p) as r:
                im=r.raw_image_visible; bl=np.array(r.black_level_per_channel).mean()
                H,W=im.shape; c=im[H//2-300:H//2+300:2, W//2-300:W//2+300:2].astype(np.float32)
                means.append((c.mean()-bl, r.white_level, bl))
        m=np.array([x[0] for x in means])
        print(f'{d}/{t}: n={len(fs)} exposures={dict(exps)} centerADU-black mean={m.mean():.0f} min={m.min():.0f} max={m.max():.0f}  white={means[0][1]} black={means[0][2]:.0f}', flush=True)
with rawpy.imread(os.path.join(root,'October 19/Lights',sorted(os.listdir(os.path.join(root,'October 19/Lights')))[0])) as r:
    print('sizes', r.raw_image_visible.shape, 'pattern', r.color_desc, r.raw_pattern.tolist())
