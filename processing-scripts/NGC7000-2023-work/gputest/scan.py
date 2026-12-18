import os, hashlib, collections, time
R=os.path.expanduser('~/Library/CloudStorage/OneDrive-Personal/Astrophotography/NGC 7000/July 10 & 11- NGC 7000')
F=[]
for d,_,fs in os.walk(R):
    for f in fs:
        p=os.path.join(d,f); s=os.stat(p)
        F.append((os.path.relpath(p,R),s.st_size,s.st_blocks*512>=s.st_size,s.st_mtime))
G=collections.defaultdict(lambda:[0,0])
for r,s,l,m in F:
    k=(os.path.dirname(r) or '.', os.path.splitext(r)[1].lower()); G[k][0]+=1; G[k][1]+=s
for k in sorted(G): print('%-28s %-7s %4d %8.2f GB'%(k[0],k[1],G[k][0],G[k][1]/1e9))
print('TOTAL',len(F),round(sum(x[1] for x in F)/1e9,2),'GB')
print('--- non-raw, non-txt files')
for r,s,l,m in sorted(F):
    if os.path.splitext(r)[1].lower() not in ('.cr2','.txt'):
        print('%8.1f MB %s %s %s'%(s/1e6,time.strftime('%Y-%m-%d',time.localtime(m)),'local' if l else 'CLOUD',r))
print('--- exact duplicates (same size, then hashed; local files only)')
S=collections.defaultdict(list)
for r,s,l,m in F:
    if s>0: S[s].append((r,l))
H=collections.defaultdict(list); skipped=0
for s,v in S.items():
    if len(v)<2: continue
    for r,l in v:
        if not l: skipped+=1; continue
        h=hashlib.md5()
        with open(os.path.join(R,r),'rb') as fh:
            for b in iter(lambda:fh.read(1<<22),b''): h.update(b)
        H[(s,h.hexdigest())].append(r)
for (s,_),v in H.items():
    if len(v)>1: print(round(s/1e6,1),'MB',v)
print('cloud-only same-size files not compared:',skipped)
