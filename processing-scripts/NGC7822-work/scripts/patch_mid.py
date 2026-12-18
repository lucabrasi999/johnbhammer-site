p='/Users/USER/NGC7822-work/scripts/finish_7822.py'
s=open(p).read()
assert "'--mid'" not in s and "V6" not in s
s=s.replace("ap.add_argument('--lift', action='store_true');", "ap.add_argument('--lift', action='store_true'); ap.add_argument('--mid', action='store_true');",1)
s=s.replace("print('sky zero  dark'", "SKY['mid'] = 0.5 * (SKY['dark'] + SKY['p35'])                      # halfway between the two sky zeros\nprint('sky zero  dark'",1)
blk='''V6 = {   # one version halfway between the final (D, knee 0.25) and lift 1 (John, 18 Dec 2026)
 'M': (dict(NL, skymode='mid', bpf=1.25, k=13, ls=2.0), STARS_A, 0.05, 'halfway between the final and lift 1'),
}
'''
s=s.replace("if a.four: V = V4\n", blk+"if a.four: V = V4\n",1)
s=s.replace("if a.lift: V = V5\n","if a.lift: V = V5\nif a.mid: V = V6\n",1)
assert 'a.mid' in s and "SKY['mid']" in s and 'V6' in s
open(p,'w').write(s); print('patched')
