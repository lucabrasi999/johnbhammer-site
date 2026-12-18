import os
W=os.path.expanduser('~/NGC6960-work'); M=W+'/masters'
L=['requires 1.4.0','set32bits','setext fit']
os.makedirs(M,exist_ok=True)
L+=[f'cd {W}/bias',f'convert bias -out={M}/proc_bias',f'cd {M}/proc_bias','stack bias rej w 3 3 -nonorm -out=../bias_master']
for n in ('N1','N2'):
    L+=[f'cd {W}/nights/{n}/darks',f'convert dark -out={M}/proc_dark_{n}',f'cd {M}/proc_dark_{n}',f'stack dark rej w 3 3 -nonorm -out=../dark_{n}']
    L+=[f'cd {W}/nights/{n}/flats',f'convert flat -out={M}/proc_flat_{n}',f'cd {M}/proc_flat_{n}',f'calibrate flat -bias={M}/bias_master.fit',f'stack pp_flat rej w 3 3 -norm=mul -out=../flat_{n}']
for n in ('N1','N2'):
    pd=f'{W}/proc/{n}'; os.makedirs(pd,exist_ok=True)
    L+=[f'cd {W}/nights/{n}/lights',f'convert {n} -out={pd}',f'cd {pd}',
        f'calibrate {n} -dark={M}/dark_{n}.fit -flat={M}/flat_{n}.fit -cc=dark -cfa -equalize_cfa -debayer -prefix=pp_']
L.append('close')
open(W+'/scripts/cal.ssf','w').write('\n'.join(L)+'\n'); print(len(L),'lines')
