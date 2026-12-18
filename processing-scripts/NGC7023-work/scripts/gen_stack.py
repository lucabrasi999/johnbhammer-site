import os, ast
W=os.path.expanduser('~/NGC7023-work')
rej=ast.literal_eval(open(W+'/scripts/reject.txt').read())
L=['requires 1.4.0','set32bits','setext fit']
for name in ('oct','aug'):
    L+=[f'cd {W}/reg_{name}_seq']
    for i in rej[name]: L.append(f'unselect {name}_ {i} {i}')
    L+=[f'seqapplyreg {name}_ -framing=min -filter-included',
        f'stack r_{name}_ rej w 3 3 -norm=addscale -weight=noise -filter-included -32b -out={W}/stack_{name}']
L.append('close')
open(W+'/scripts/stack.ssf','w').write('\n'.join(L)+'\n'); print(len(L))
