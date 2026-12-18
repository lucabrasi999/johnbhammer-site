# per-band frame screening from the common registration (ALL_.seq)
import os,glob,re,numpy as np
W=os.path.expanduser('~/mnt/NGC7000-work')
R=[];sel=[]
for l in open(W+'/all/ALL_.seq'):
    if l.startswith('I '): sel.append(int(l.split()[2]))
    if l.startswith(('R0 ','R* ')):
        t=l.split(); R.append([float(t[1]),float(t[3]),float(t[5]),int(t[6]),float(t[4])])  # fwhm, round, bkg, stars, quality
R=np.array(R); assert len(R)==440,len(R)
SRC=os.path.expanduser('~/mnt/OneDrive-Personal/Astrophotography/NGC 7000 - 2025')
names={k:sorted(f for f in os.listdir(f'{SRC}/{d}/Lights') if f.endswith('.fit')) for k,d in (('ha','Ha - OIII'),('sii','OIII - SIII'))}
groups=[('Ha',0,'ha'),('SII',100,'sii'),('OIII_a',220,'ha'),('OIII_s',320,'sii')]
for band,st,k in groups:
    L=names[k]; r=R[st:st+len(L)]; ok=r[:,3]>0
    ms,mb,mf=np.median(r[ok,3]),np.median(r[ok,2]),np.median(r[ok,0])
    print(f'\n== {band}: {len(L)} frames  med fwhm {mf:.2f}  stars {ms:.0f}  bkg {mb:.6f}')
    step=max(1,len(L)//12)
    for a in range(0,len(L),step):
        b=r[a:a+step]; t=re.search(r'_(\d{8})-(\d{4})',L[a]).groups()
        print('   #%3d-%3d %s  stars %.2f  bkg %.2f  fwhm %.2f  round %.2f'%(a+1,a+len(b),t[1],np.median(b[:,3])/ms,np.median(b[:,2])/mb,np.median(b[:,0]),np.median(b[:,1])))
    bad=[]
    for i,(f,row) in enumerate(zip(L,r)):
        why=[]
        if row[3]==0 or not sel[st+i]: why=['notreg']
        else:
            if row[3]<0.5*ms: why.append('stars%.2f'%(row[3]/ms))
            if row[2]>1.6*mb: why.append('bkg%.1f'%(row[2]/mb))
            if row[1]<0.55: why.append('round%.2f'%row[1])
            if row[0]>1.5*mf: why.append('fwhm%.1f'%row[0])
        if why: bad.append('%d:%s@%s'%(i+1,'+'.join(why),re.search(r'_\d{8}-(\d{4})',f).group(1)))
    print('  flagged',len(bad),' '.join(bad))
