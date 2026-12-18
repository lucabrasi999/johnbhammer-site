import os, glob, shutil
W=os.path.expanduser('~/NGC7023-work'); M=W+'/masters'; T=W+'/test'
shutil.rmtree(T,ignore_errors=True); os.makedirs(T)
L=['requires 1.4.0','set32bits','setext fit']
variants={'O19':['O18','N7'],'O22':['O22','N7','O18'],'O23':['O23','N7','O18'],'O24':['O24','N7','O18']}
for n,vs in variants.items():
    src=sorted(glob.glob(f'{W}/nights/{n}/lights/*.CR2'))[:24]
    ld=f'{T}/{n}_lights'; os.makedirs(ld)
    for p in src: os.symlink(os.path.realpath(p), f'{ld}/{os.path.basename(p)}')
    pd=f'{T}/{n}_proc'; os.makedirs(pd)
    L+=[f'cd {ld}',f'convert light -out={pd}',f'cd {pd}']
    for v in vs:
        L+=[f'calibrate light -dark={M}/dark_{n}.fit -flat={M}/flat_{v}.fit -cc=dark -cfa -equalize_cfa -debayer -prefix={v}_',
            f'stack {v}_light rej w 3 3 -norm=addscale -out=../test_{n}_{v}']
L.append('close')
open(W+'/scripts/flat_test.ssf','w').write('\n'.join(L)+'\n')
