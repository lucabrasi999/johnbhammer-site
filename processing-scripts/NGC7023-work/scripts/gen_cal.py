import os
W=os.path.expanduser('~/NGC7023-work'); M=W+'/masters'
flat={'A18':'A18','A19':'A19','O19':'N7','O22':'N7','O23':'N7','O24':'N7'}
L=['requires 1.4.0','set32bits','setext fit']
for n in ['O19','O22','O23','O24','A18','A19']:
    pd=f'{W}/proc/{n}'; os.makedirs(pd,exist_ok=True)
    L+=[f'cd {W}/nights/{n}/lights',f'convert {n} -out={pd}',f'cd {pd}',
        f'calibrate {n} -dark={M}/dark_{n}.fit -flat={M}/flat_{flat[n]}.fit -cc=dark -cfa -equalize_cfa -debayer -prefix=pp_']
L.append('close')
open(W+'/scripts/cal.ssf','w').write('\n'.join(L)+'\n')
