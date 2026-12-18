import os, struct, shutil, collections
root = os.path.expanduser('~/Library/CloudStorage/OneDrive-Personal/Astrophotography/NGC 7822')
W = os.path.expanduser('~/NGC7822-work')
def exp(p):
    with open(p,'rb') as f:
        h=f.read(8); f.seek(struct.unpack('<I',h[4:8])[0]); n=struct.unpack('<H',f.read(2))[0]; tags={}
        for _ in range(n):
            tag,typ,cnt,v=struct.unpack('<HHI4s',f.read(12)); tags[tag]=(typ,cnt,v)
        f.seek(struct.unpack('<I',tags[0x8769][2])[0]); n=struct.unpack('<H',f.read(2))[0]; t={}
        for _ in range(n):
            tag,typ,cnt,v=struct.unpack('<HHI4s',f.read(12)); t[tag]=(typ,cnt,v)
        f.seek(struct.unpack('<I',t[0x829A][2])[0]); a,b=struct.unpack('<II',f.read(8))
        return a/b
def cr2(night, t):
    fd=os.path.join(root,night,t); return [os.path.join(fd,x) for x in sorted(os.listdir(fd)) if x.lower().endswith('.cr2') and not x.startswith('~')]
def link(src, dstdir):
    os.makedirs(dstdir, exist_ok=True); os.symlink(src, os.path.join(dstdir, os.path.basename(src)))
for d in ('nights','bias'): shutil.rmtree(os.path.join(W,d), ignore_errors=True)
NIGHTS={'S2':'Sept 2','S3':'Sept 3','S4':'Sept 4'}
cnt={}; ex=collections.defaultdict(set)
for k,nd in NIGHTS.items():
    for t,key in (('Lights','lights'),('Darks','darks'),('Flats','flats')):
        for p in cr2(nd,t):
            link(p, os.path.join(W,'nights',k,key)); cnt[(k,key)]=cnt.get((k,key),0)+1; ex[(k,key)].add(round(exp(p),4))
nb=0; skipped=[]
for k,nd in NIGHTS.items():
    for p in cr2(nd,'Bias'):
        e=exp(p)
        if abs(e-0.001)<1e-6:
            # keep file names unique across nights (IMG numbers already are)
            link(p, os.path.join(W,'bias')); nb+=1
        else: skipped.append((os.path.basename(p),round(e,5)))
for k in sorted(cnt): print(k, cnt[k])
for k in sorted(ex): print('exposures', k, sorted(ex[k]))
print('bias used',nb,'skipped',skipped)
