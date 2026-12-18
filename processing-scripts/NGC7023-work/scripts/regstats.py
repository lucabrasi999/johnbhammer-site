import numpy as np, sys, os
def parse(seq):
    rows=[]
    inc=[]
    for l in open(seq):
        if l.startswith('I '): inc.append(int(l.split()[2]))
        if l.startswith('R'):
            t=l.split()
            if len(t)>=9 and t[7]=='H':
                rows.append([float(x) for x in t[1:7]]+[float(x) for x in t[8:17]])
            else: rows.append([np.nan]*6+[np.nan]*9)
    return np.array(rows), inc
groups={'oct':[('O19',60),('O22',59),('O23',59),('O24',37)],'aug':[('A18',77),('A19',58)]}
for name,gs in groups.items():
    seq=os.path.expanduser(f'~/NGC7023-work/reg_{name}_seq/{name}_.seq')
    d,inc=parse(seq); print(f'=== {name}: {len(d)} frames, {np.isnan(d[:,0]).sum()} without registration')
    i=0
    for g,n in gs:
        s=d[i:i+n]; 
        ok=~np.isnan(s[:,0])
        th=np.degrees(np.arctan2(s[:,9],s[:,8]))  # h10/h00 approx
        print(f'{g}: n={n} reg={ok.sum()}  FWHM med {np.nanmedian(s[:,0]):.2f} (min {np.nanmin(s[:,0]):.2f} max {np.nanmax(s[:,0]):.2f})  round med {np.nanmedian(s[:,2]):.2f} (min {np.nanmin(s[:,2]):.2f})  stars med {np.nanmedian(s[:,5]):.0f} (min {np.nanmin(s[:,5]):.0f})  bkg med {np.nanmedian(s[:,4])*1000:.2f}e-3 (min {np.nanmin(s[:,4])*1000:.2f} max {np.nanmax(s[:,4])*1000:.2f})  shiftx {np.nanmedian(s[:,8]):.0f} shifty {np.nanmedian(s[:,11]):.0f}  rot med {np.nanmedian(th):.2f}deg')
        i+=n
    bad=np.where(np.isnan(d[:,0]))[0]+1
    print('unregistered indices:',bad.tolist())
    # outliers
    fw=d[:,0]; med=np.nanmedian(fw); mad=1.4826*np.nanmedian(np.abs(fw-med))
    rd=d[:,2]; ns=d[:,5]
    flag=[(k+1,round(fw[k],2),round(rd[k],2),int(ns[k])) for k in range(len(d)) if (not np.isnan(fw[k])) and (fw[k]>med+3*mad or rd[k]<0.7 or ns[k]<0.5*np.nanmedian(ns))]
    print('outliers (index, fwhm, roundness, stars):',flag[:40])
