import os, collections, sys
sys.path.insert(0, os.path.expanduser('~/NGC7023-work/scripts'))
import numpy as np, rawpy
exec(open(os.path.expanduser('~/NGC7023-work/scripts/survey_calib.py')).read().split("for d in ['August 18'")[0])
G=collections.defaultdict(list)
for d in ['August 18','August 19','October 19','October 22','October 23','October 24']:
    fd=os.path.join(root,d,'Flats')
    for x in sorted(os.listdir(fd)):
        if not x.lower().endswith('.cr2'): continue
        p=os.path.join(fd,x); e,iso=exif(p)
        with rawpy.imread(p) as r:
            im=r.raw_image_visible.astype(np.float32)-2048; H,W=im.shape
            c=im[H//2-200:H//2+200,W//2-200:W//2+200].mean(); k=im[:300,:300].mean()
            # per-CFA-channel means in the center (R, G, B) to see color of the panel
            cc=im[H//2-200:H//2+200,W//2-200:W//2+200]; col=r.raw_colors_visible[H//2-200:H//2+200,W//2-200:W//2+200]
            R=cc[col==0].mean(); Gm=cc[(col==1)|(col==3)].mean(); B=cc[col==2].mean()
        G[(d,e)].append((c,k/c,R/Gm,B/Gm,x))
for (d,e),v in G.items():
    a=np.array([(c,k,r,b) for c,k,r,b,_ in v])
    print(f'{d} {e}s n={len(v)} center={a[:,0].mean():.0f} (min {a[:,0].min():.0f} max {a[:,0].max():.0f}) corner/center={a[:,1].mean():.2f} R/G={a[:,2].mean():.2f} B/G={a[:,3].mean():.2f} files {v[0][4]}..{v[-1][4]}', flush=True)
