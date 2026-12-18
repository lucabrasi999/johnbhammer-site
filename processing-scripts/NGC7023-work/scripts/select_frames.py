import numpy as np, os, sys
sys.path.insert(0, os.path.expanduser('~/NGC7023-work/scripts'))
src=open(os.path.expanduser('~/NGC7023-work/scripts/regstats.py')).read().split("groups=")[0]
ns={}; exec(src, ns); parse=ns['parse']
groups={'oct':[('O19',60),('O22',59),('O23',59),('O24',37)],'aug':[('A18',77),('A19',58)]}
out={}
for name,gs in groups.items():
    d,_=parse(os.path.expanduser(f'~/NGC7023-work/reg_{name}_seq/{name}_.seq'))
    i=0; bad=[]; why={}
    for g,n in gs:
        s=d[i:i+n]
        fw=s[:,0]; rd=s[:,2]; st=s[:,5]; bk=s[:,4]
        okm=(fw>0)&(st>0)
        mfw=np.median(fw[okm]); sfw=1.4826*np.median(np.abs(fw[okm]-mfw)); mst=np.median(st[okm]); mbk=np.median(bk[okm])
        for k in range(n):
            r=[]
            if not okm[k]: r.append('not registered')
            else:
                if rd[k]<0.65: r.append(f'round {rd[k]:.2f}')
                if fw[k]>max(mfw+3*sfw,1.4*mfw): r.append(f'FWHM {fw[k]:.1f}')
                if st[k]<0.25*mst: r.append(f'stars {int(st[k])}')
                if bk[k]>1.6*mbk: r.append(f'bkg {bk[k]/mbk:.1f}x')
            if r: bad.append(i+k+1); why[i+k+1]=(g,k+1,', '.join(r))
        print(f'{g}: reject {sum(1 for b in bad if i<b<=i+n)} of {n}')
        i+=n
    out[name]=bad
    for b in bad: print('  ',name,b,why[b])
    print(name,'keep',len(d)-len(bad),'of',len(d), 'hours', 'n/a')
open(os.path.expanduser('~/NGC7023-work/scripts/reject.txt'),'w').write(repr(out))
