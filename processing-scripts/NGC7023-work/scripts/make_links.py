import os, struct, shutil
root = os.path.expanduser('~/Library/CloudStorage/OneDrive-Personal/Astrophotography/NGC 7023')
W = os.path.expanduser('~/NGC7023-work')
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
def link(src, dstdir):
    os.makedirs(dstdir, exist_ok=True)
    os.symlink(src, os.path.join(dstdir, os.path.basename(src)))
def cr2(d,t): 
    fd=os.path.join(root,d,t); return [os.path.join(fd,x) for x in sorted(os.listdir(fd)) if x.lower().endswith('.cr2')]
def num(p): return int(os.path.basename(p)[4:8])
shutil.rmtree(os.path.join(W,'nights'), ignore_errors=True); shutil.rmtree(os.path.join(W,'bias'), ignore_errors=True)
shutil.rmtree(os.path.join(W,'flats_sets'), ignore_errors=True)
nights = {'A18':'August 18','A19':'August 19','O19':'October 19','O22':'October 22','O23':'October 23','O24':'October 24'}
nb=0
for k,d in nights.items():
    nd=os.path.join(W,'nights',k)
    for p in cr2(d,'Lights'): link(p, os.path.join(nd,'lights'))
    for p in cr2(d,'Darks'):
        if exp(p)>100: link(p, os.path.join(nd,'darks'))
    if k!='O19':
        for p in cr2(d,'Flats'): link(p, os.path.join(nd,'flats'))
    for p in cr2(d,'Bias'):
        if abs(exp(p)-0.001)<1e-6: link(p, os.path.join(W,'bias')); nb+=1
# October 19 flats: three sets
for p in cr2('October 19','Flats'):
    n=num(p)
    if 8480<=n<=8509: link(p, os.path.join(W,'flats_sets','O18'))
    elif 9049<=n<=9111: link(p, os.path.join(W,'flats_sets','N7'))
    link(p, os.path.join(W,'nights','O19','flats')) if 8480<=n<=8509 else None
# all own flats for the test of N7 on each night are made later from flats_sets/N7
for k in nights:
    for t in ('lights','darks','flats'):
        d=os.path.join(W,'nights',k,t)
        print(k,t,len(os.listdir(d)) if os.path.isdir(d) else 0)
print('bias',nb,'flats_sets',{s:len(os.listdir(os.path.join(W,'flats_sets',s))) for s in os.listdir(os.path.join(W,'flats_sets'))})
