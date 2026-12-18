p='/Users/USER/NGC7822-work/scripts/finish_7822.py'
s=open(p).read()
assert "'--lift'" not in s
s=s.replace("ap.add_argument('--combo', action='store_true');", "ap.add_argument('--lift', action='store_true'); ap.add_argument('--combo', action='store_true');",1)
block='''NL = dict(NF, oacc=1.0, sat=1.3, knee=0.25)                        # John's chosen final (D with knee 0.25)
V5 = {   # four strengths of a lifted black point and stretch on D, with extra smoothing of the faint gas (18 Dec 2026)
 'A': (dict(NL, skymode='dark', bpf=1.0, k=14, ls=2.5), STARS_A, 0.05, 'lift 1: sky zero from the darkest sky (keeps the haze), slightly stronger stretch'),
 'B': (dict(NL, skymode='dark', bpf=0.5, k=18, ls=3.0, cs=8), STARS_A, 0.06, 'lift 2'),
 'C': (dict(NL, skymode='dark', bpf=0.0, k=24, ls=3.5, cs=10), STARS_A, 0.07, 'lift 3'),
 'D': (dict(NL, skymode='dark', bpf=-0.5, k=32, ls=4.0, cs=12), STARS_A, 0.08, 'lift 4'),
}
'''
s=s.replace("if a.four: V = V4\n", block+"if a.four: V = V4\nif a.lift: V = V5\n",1)
assert 'V5' in s and "a.lift" in s
open(p,'w').write(s)
print('patched')
