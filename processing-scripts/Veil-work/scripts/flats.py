import glob,os,numpy as np,sys,collections
def read(p):
    with open(p,'rb') as f:
        h={};n=0
        while True:
            b=f.read(2880);n+=2880
            end=False
            for i in range(0,2880,80):
                c=b[i:i+80].decode('ascii','replace')
                if c[:8].strip()=='END': end=True;break
                if c[8:10]=='= ': h[c[:8].strip()]=c[10:].split(' /')[0].strip().strip("'").strip()
            if end: break
        x,y=int(h['NAXIS1']),int(h['NAXIS2'])
        d=np.frombuffer(f.read(x*y*2),'>i2').astype(np.float32)+float(h.get('BZERO',0))
    return h,d.reshape(y,x)
for d in sys.argv[1:]:
    g=collections.defaultdict(list)
    for p in sorted(glob.glob(d+'/*.fit')):
        try: h,a=read(p)
        except OSError: continue
        q=a[::2,::2],a[::2,1::2],a[1::2,::2],a[1::2,1::2]
        g[(os.path.basename(p).split('_')[1], os.path.basename(p).split('_')[3][:8], h.get('GAIN'))].append([np.median(v) for v in q])
    for k,v in sorted(g.items()):
        v=np.array(v); print(d,k,len(v),'R %.0f G1 %.0f G2 %.0f B %.0f'%tuple(v.mean(0)),'spread %.0f'%v[:,1].std())
