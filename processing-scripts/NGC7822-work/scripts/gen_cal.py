import os
W=os.path.expanduser('~/NGC7822-work'); M=W+'/masters'
L=['requires 1.4.0','set32bits','setext fit']
os.makedirs(M,exist_ok=True)
for n in ('S2','S3','S4'):
    os.makedirs(f'{M}/proc_dark_{n}',exist_ok=True); os.makedirs(f'{M}/proc_flat_{n}',exist_ok=True); os.makedirs(f'{W}/proc/{n}',exist_ok=True)
os.makedirs(f'{M}/proc_bias',exist_ok=True)
# one bias master from all 29 frames (same ISO 1600, 1/1000 s), as in the NGC 6960 run
L+=[f'cd {W}/bias',f'convert bias -out={M}/proc_bias',f'cd {M}/proc_bias','stack bias rej w 3 3 -nonorm -out=../bias_master']
for n in ('S2','S3','S4'):
    L+=[f'cd {W}/nights/{n}/darks',f'convert dark -out={M}/proc_dark_{n}',f'cd {M}/proc_dark_{n}',f'stack dark rej w 3 3 -nonorm -out=../dark_{n}']
    L+=[f'cd {W}/nights/{n}/flats',f'convert flat -out={M}/proc_flat_{n}',f'cd {M}/proc_flat_{n}',f'calibrate flat -bias={M}/bias_master.fit',f'stack pp_flat rej w 3 3 -norm=mul -out=../flat_{n}']
for n in ('S2','S3','S4'):
    pd=f'{W}/proc/{n}'
    L+=[f'cd {W}/nights/{n}/lights',f'convert {n} -out={pd}',f'cd {pd}',
        f'calibrate {n} -dark={M}/dark_{n}.fit -flat={M}/flat_{n}.fit -cc=dark -cfa -equalize_cfa -debayer -prefix=pp_']
L.append('close')
open(W+'/scripts/cal.ssf','w').write('\n'.join(L)+'\n'); print(len(L),'lines')
