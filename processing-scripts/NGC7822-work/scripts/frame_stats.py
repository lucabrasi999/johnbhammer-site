import numpy as np, os
W=os.path.expanduser('~/NGC7822-work')
rows=[]
for l in open(W+'/reg_all_seq/all_.seq'):
    if l.startswith('R'):
        t=l.split()
        if 'H' in t:
            h=t.index('H'); rows.append([float(x) for x in t[1:h]]+[float(x) for x in t[h+1:h+10]])
        else: rows.append([np.nan]*15)
d=np.array(rows); print('registered rows',len(d),'with data',int(np.isfinite(d[:,0]).sum()))
fw,wfw,rd,q,bk,st=d[:,0],d[:,1],d[:,2],d[:,3],d[:,4],d[:,5]
ang=np.degrees(np.arctan2(d[:,7],d[:,6]))
for g,(a,b) in {'Sept 2':(0,78),'Sept 3':(78,146),'Sept 4':(146,225)}.items():
    s=slice(a,b)
    print(f'{g}: n={b-a} FWHM med {np.nanmedian(fw[s]):.2f} [{np.nanmin(fw[s]):.2f}-{np.nanmax(fw[s]):.2f}]  round med {np.nanmedian(rd[s]):.2f} [min {np.nanmin(rd[s]):.2f}]  stars med {np.nanmedian(st[s]):.0f} [min {np.nanmin(st[s]):.0f}]  bkg med {np.nanmedian(bk[s])*1000:.2f}e-3 [{np.nanmin(bk[s])*1000:.2f}-{np.nanmax(bk[s])*1000:.2f}]  rot med {np.nanmedian(ang[s]):.2f} deg [{np.nanmin(ang[s]):.2f}..{np.nanmax(ang[s]):.2f}]  dx {np.nanmedian(d[s,8]):.0f} dy {np.nanmedian(d[s,11]):.0f}')
print('failed/NaN frames', [i+1 for i in range(len(d)) if not np.isfinite(d[i,0])])
# what the NGC 6960 thresholds would have kept
keep=(rd>=0.65)&(fw<=5.0)&(st>=250)
print('NGC6960-style filter (round>=0.65, FWHM<=5.0, >=250 stars) keeps per night:', [int(keep[a:b].sum()) for a,b in ((0,78),(78,146),(146,225))])
keep2=(rd>=0.65)&(fw<=5.0)
print('FWHM/round only keeps per night:', [int(keep2[a:b].sum()) for a,b in ((0,78),(78,146),(146,225))])
