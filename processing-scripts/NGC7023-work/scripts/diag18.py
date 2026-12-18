import numpy as np, re
src=open('scripts/colormatch.py').read().split("fo = phot(oct_)")[0]
exec(src)
fo=phot(oct_)
a=np.load(W0+'/A18_on_oct.npy'); m=np.load(W0+'/A18_mask.npy'); fa=phot(a,m)
idx=[i for i in range(len(fo)) if fo[i] is not None and fa[i] is not None]
O=np.array([fo[i] for i in idx]); A=np.array([fa[i] for i in idx]); col=g[idx,3]; mag=g[idx,2]
print('n',len(idx))
for lo,hi in [(10.3,11.3),(11.3,12.0),(12.0,12.7),(12.7,13.8)]:
    k=(mag>=lo)&(mag<hi)
    r=A[k]/O[k]
    # colour-independent ratio scatter: ratio G, and ratio R/G, B/G
    rg=(A[k,0]/A[k,1])/(O[k,0]/O[k,1]); bg=(A[k,2]/A[k,1])/(O[k,2]/O[k,1])
    print('G %.1f-%.1f n=%d  A/O ratio med R %.3f G %.3f B %.3f ; rel scatter R %.3f G %.3f B %.3f ; (R/G)ratio scatter %.3f (B/G) %.3f'%(lo,hi,k.sum(),*np.median(r,0),*[1.4826*np.median(np.abs(r[:,c]/np.median(r[:,c])-1)) for c in range(3)],1.4826*np.median(np.abs(rg/np.median(rg)-1)),1.4826*np.median(np.abs(bg/np.median(bg)-1))))
# colour dependence: ratio A/O per channel vs BP-RP
k=mag<12.7
for c,nm in enumerate('RGB'):
    r=A[k,c]/O[k,c]; p=np.polyfit(col[k]-0.82,np.log(r),1); res=np.log(r)-np.polyval(p,col[k]-0.82)
    print(nm,'log(A/O) vs BP-RP: slope %.3f intercept(ratio) %.3f resid scatter %.3f'%(p[0],np.exp(p[1]),1.4826*np.median(np.abs(res))))
# position dependence of G ratio
x_=x[idx]; y_=y[idx]; r=A[:,1]/O[:,1]
print('G ratio vs x (corr)',np.corrcoef(x_,r)[0,1].round(3),'vs y',np.corrcoef(y_,r)[0,1].round(3))
