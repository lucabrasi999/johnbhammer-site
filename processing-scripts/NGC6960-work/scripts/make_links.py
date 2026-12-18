import os, struct, shutil
root = os.path.expanduser('~/Library/CloudStorage/OneDrive-Personal/Astrophotography/NGC 6960')
W = os.path.expanduser('~/NGC6960-work')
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
def num(p): return int(os.path.basename(p)[4:8])
def cr2(t):
    fd=os.path.join(root,t); return [os.path.join(fd,x) for x in sorted(os.listdir(fd)) if x.lower().endswith('.cr2')]
def link(src, dstdir):
    os.makedirs(dstdir, exist_ok=True); os.symlink(src, os.path.join(dstdir, os.path.basename(src)))
for d in ('nights','bias'): shutil.rmtree(os.path.join(W,d), ignore_errors=True)
# night 1 = 19-20 July 2023 (IMG_7330-7441), night 2 = 21-22 July 2023 (IMG_7442-7554)
def night(n): return 'N1' if n<=7441 else 'N2'
cnt={}
for t,key in (('Lights','lights'),('Darks','darks'),('Flats','flats')):
    for p in cr2(t):
        k=night(num(p)); link(p, os.path.join(W,'nights',k,key)); cnt[(k,key)]=cnt.get((k,key),0)+1
nb=0; skipped=[]
for p in cr2('Bias'):
    if abs(exp(p)-0.001)<1e-6: link(p, os.path.join(W,'bias')); nb+=1
    else: skipped.append((os.path.basename(p),round(exp(p),5)))
print(cnt); print('bias used',nb,'skipped',skipped)
print('dark exp sample', {os.path.basename(p):round(exp(p),1) for p in cr2('Darks')[:2]})
