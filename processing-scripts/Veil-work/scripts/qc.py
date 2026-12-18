import sys,glob,os,re,numpy as np
def parse(seq):
    R=[];sel=[]
    for l in open(seq):
        if l.startswith('I '): sel.append(int(l.split()[2]))
        if l.startswith('R0 ') or l.startswith('R* ') : 
            t=l.split(); R.append([float(t[1]),float(t[3]),float(t[5]),int(t[6]),float(t[8]),float(t[13]) if len(t)>13 else 0])
    return np.array(R),sel
def names(session,nights):
    base=os.path.expanduser('~/mnt/Veil-work/input/%s'%session); out=[]
    for n in nights:
        out+=[(n,f) for f in sorted(os.listdir(base+'/'+n))]
    return out
session,seq=sys.argv[1],sys.argv[2]
R,sel=parse(seq); N=names(session,['n1','n2'])
assert len(R)==len(N),(len(R),len(N))
T=[re.search(r'_(\d{8})-(\d{4})',f).groups() for n,f in N]
ok=R[:,3]>0
med={k:np.median(R[ok,i]) for k,i in (('fwhm',0),('round',1),('bkg',2),('stars',3))}
print(seq,'medians',{k:round(float(v),5) for k,v in med.items()},'unregistered',[i+1 for i in range(len(R)) if not sel[i]])
step=8
for s in range(0,len(R),step):
    b=R[s:s+step]; print('%3d-%3d %s %s  fwhm %.2f  round %.2f  bkg %.2f  stars %.2f'%(s+1,min(s+step,len(R)),T[s][0][4:],T[s][1],np.median(b[:,0]),np.median(b[:,1]),np.median(b[:,2])/med['bkg'],np.median(b[:,3])/med['stars']))
bad=[]
for i,r in enumerate(R):
    why=[]
    if r[3]<0.6*med['stars']: why.append('stars%.2f'%(r[3]/med['stars']))
    if r[2]>1.25*med['bkg']: why.append('bkg%.2f'%(r[2]/med['bkg']))
    if r[0]>1.45*med['fwhm']: why.append('fwhm%.1f'%r[0])
    if r[1]<0.55: why.append('round%.2f'%r[1])
    if why or not sel[i]: bad.append((i+1,T[i][0][4:]+'-'+T[i][1],why if why else ['notreg']))
print(len(bad),'flagged'); 
for x in bad: print(*x)
