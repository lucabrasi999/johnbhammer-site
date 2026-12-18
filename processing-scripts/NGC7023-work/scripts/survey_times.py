import os, struct, collections
import numpy as np, rawpy
root = os.path.expanduser('~/Library/CloudStorage/OneDrive-Personal/Astrophotography/NGC 7023')
def dt(p):
    with open(p,'rb') as f:
        h=f.read(8); f.seek(struct.unpack('<I',h[4:8])[0]); n=struct.unpack('<H',f.read(2))[0]; tags={}
        for _ in range(n):
            tag,typ,cnt,v=struct.unpack('<HHI4s',f.read(12)); tags[tag]=(typ,cnt,v)
        f.seek(struct.unpack('<I',tags[0x8769][2])[0]); n=struct.unpack('<H',f.read(2))[0]; t={}
        for _ in range(n):
            tag,typ,cnt,v=struct.unpack('<HHI4s',f.read(12)); t[tag]=(typ,cnt,v)
        f.seek(struct.unpack('<I',t[0x9003][2])[0]); s=f.read(19).decode()
        f.seek(struct.unpack('<I',t[0x829A][2])[0]); a,b=struct.unpack('<II',f.read(8))
        return s, a/b
for d in ['August 18','August 19','October 19','October 22','October 23','October 24']:
    for t in ['Lights','Darks','Flats','Bias']:
        fd=os.path.join(root,d,t)
        fs=sorted(x for x in os.listdir(fd) if x.lower().endswith('.cr2'))
        times=[(dt(os.path.join(fd,x)),x) for x in fs]
        # split into runs separated by > 20 min gaps or exposure changes
        runs=[]; cur=[times[0]]
        for a,b in zip(times,times[1:]):
            from datetime import datetime
            ta=datetime.strptime(a[0][0],'%Y:%m:%d %H:%M:%S'); tb=datetime.strptime(b[0][0],'%Y:%m:%d %H:%M:%S')
            if (tb-ta).total_seconds()>1200 or abs(a[0][1]-b[0][1])>1e-9: runs.append(cur); cur=[b]
            else: cur.append(b)
        runs.append(cur)
        for r in runs:
            print(f'{d}/{t}: {len(r):3d} frames {r[0][1]}..{r[-1][1]}  {r[0][0][0]} -> {r[-1][0][0]}  exp {r[0][0][1]:.4g}s', flush=True)
