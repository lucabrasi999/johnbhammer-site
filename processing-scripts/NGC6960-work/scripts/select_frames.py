import numpy as np, os
W=os.path.expanduser('~/NGC6960-work')
rows=[]
for l in open(W+'/reg_all_seq/all_.seq'):
    if l.startswith('R'):
        t=l.split()
        if 'H' in t:
            h=t.index('H'); rows.append([float(x) for x in t[1:h]]+[float(x) for x in t[h+1:h+10]])
        else: rows.append([np.nan]*15)
d=np.array(rows)
names=[l.split('\t')[1].strip() for l in open(W+'/scripts/frame_map.txt')]
fw,wfw,rd,q,bk,st=d[:,0],d[:,1],d[:,2],d[:,3],d[:,4],d[:,5]
ang=np.degrees(np.arctan2(d[:,7],d[:,6]))  # h10,h00
grp={'N1':(0,53),'N2':(53,100)}
for g,(a,b) in grp.items():
    s=slice(a,b)
    print(f'{g}: n={b-a} FWHM med {np.median(fw[s]):.2f} [{fw[s].min():.2f}-{fw[s].max():.2f}]  wFWHM med {np.median(wfw[s]):.2f}  round med {np.median(rd[s]):.2f} [min {rd[s].min():.2f}]  stars med {np.median(st[s]):.0f} [min {st[s].min():.0f}]  bkg med {np.median(bk[s])*1000:.2f}e-3 [{bk[s].min()*1000:.2f}-{bk[s].max()*1000:.2f}]  rot med {np.median(ang[s]):.2f} deg  shift med ({np.median(d[s,8]):.0f},{np.median(d[s,11]):.0f})')
mfw=np.median(fw); sfw=1.4826*np.median(np.abs(fw-mfw)); mst=np.median(st); mbk=np.median(bk)
bad=[]
for i in range(100):
    r=[]
    if rd[i]<0.65: r.append(f'round {rd[i]:.2f}')
    if fw[i]>max(mfw+3*sfw,1.35*mfw): r.append(f'FWHM {fw[i]:.2f}')
    if st[i]<0.6*np.median(st[max(0,i-8):i+9]): r.append(f'stars {int(st[i])} (neighbors {np.median(st[max(0,i-8):i+9]):.0f})')
    if bk[i]>1.5*mbk: r.append(f'bkg {bk[i]/mbk:.1f}x')
    if r: bad.append(i+1); print('  flag', i+1, names[i], ', '.join(r))
print('global median FWHM %.2f MAD-sigma %.2f stars %.0f'%(mfw,sfw,mst))
print('flagged',len(bad),bad)
# trend printout: per 10 frames stars / bkg / fwhm
for a in range(0,100,10):
    s=slice(a,a+10); print(f'frames {a+1:3d}-{a+10:3d}: stars {np.median(st[s]):5.0f} bkg {np.median(bk[s])*1000:5.2f}e-3 FWHM {np.median(fw[s]):.2f} round {np.median(rd[s]):.2f}')
open(W+'/scripts/reject.txt','w').write(repr(bad))
