# per-band, per-night frame screening from the common registration
import os,re,numpy as np
exec(open(os.path.expanduser('~/mnt/Veil-work/scripts/qc.py')).read().split('session,seq=')[0])
R,sel=parse(os.path.expanduser('~/mnt/Veil-work/all/ALL_.seq'))
assert len(R)==904,len(R)
nm={(s,n):sorted(os.listdir(os.path.expanduser('~/mnt/Veil-work/input/%s/%s'%(s,n)))) for s in ('aug','oct') for n in ('n1','n2')}
groups=[]; start=0
for band,s in (('Ha','aug'),('SII','oct'),('OIII_a','aug'),('OIII_o','oct')):
    for n in ('n1','n2'):
        L=nm[(s,n)]; groups.append((band,s,n,start,L)); start+=len(L)
assert start==904
reject={}
for band,s,n,st,L in groups:
    r=R[st:st+len(L)]; ok=r[:,3]>0
    ms,mb,mf=np.median(r[ok,3]),np.median(r[ok,2]),np.median(r[ok,0])
    bad=[]
    for i,(f,row) in enumerate(zip(L,r)):
        why=[]
        if row[3]==0 or not sel[st+i]: why=['notreg']
        else:
            if row[3]<0.45*ms: why.append('stars%.2f'%(row[3]/ms))
            if row[2]>1.9*mb: why.append('bkg%.1f'%(row[2]/mb))
            if row[1]<0.55: why.append('round%.2f'%row[1])
            if row[0]>5: why.append('fwhm%.1f'%row[0])
        if why: bad.append((st+i+1,i+1,re.search(r'_(\d{8}-\d{4})',f).group(1)[4:],'+'.join(why)))
    print('\n%s %s %s: %d frames, idx %d-%d, med fwhm %.2f stars %d bkg %.5f, reject %d'%(band,s,n,len(L),st+1,st+len(L),mf,ms,mb,len(bad)))
    step=max(1,len(L)//10)
    print('  trend(stars/bkg/fwhm):',' '.join('%.1f/%.1f/%.1f'%(np.median(r[a:a+step,3])/ms,np.median(r[a:a+step,2])/mb,np.median(r[a:a+step,0])) for a in range(0,len(L),step)))
    print('  ',' '.join('%d:%s@%s'%(b[1],b[3],b[2][5:]) for b in bad))
    reject[(band,n)]=[b[0] for b in bad]
