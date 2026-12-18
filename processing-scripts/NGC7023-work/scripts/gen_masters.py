import os
W=os.path.expanduser('~/NGC7023-work'); M=W+'/masters'
L=['requires 1.4.0','set32bits','setext fit']
# bias
os.makedirs(M+'/proc_bias',exist_ok=True)
L+= [f'cd {W}/bias','convert bias -out='+M+'/proc_bias',f'cd {M}/proc_bias','stack bias rej w 3 3 -nonorm -out=../bias_master']
# darks
for n in ['A18','A19','O19','O22','O23','O24']:
    os.makedirs(f'{M}/proc_dark_{n}',exist_ok=True)
    L+= [f'cd {W}/nights/{n}/darks',f'convert dark -out={M}/proc_dark_{n}',f'cd {M}/proc_dark_{n}',f'stack dark rej w 3 3 -nonorm -out=../dark_{n}']
# flats
sets={'A18':W+'/nights/A18/flats','A19':W+'/nights/A19/flats','O18':W+'/flats_sets/O18','N7':W+'/flats_sets/N7',
      'O22':W+'/nights/O22/flats','O23':W+'/nights/O23/flats','O24':W+'/nights/O24/flats'}
for n,p in sets.items():
    os.makedirs(f'{M}/proc_flat_{n}',exist_ok=True)
    L+= [f'cd {p}',f'convert flat -out={M}/proc_flat_{n}',f'cd {M}/proc_flat_{n}',f'calibrate flat -bias={M}/bias_master.fit',f'stack pp_flat rej w 3 3 -norm=mul -out=../flat_{n}']
L.append('close')
open(W+'/scripts/masters.ssf','w').write('\n'.join(L)+'\n')
print(len(L),'lines')
