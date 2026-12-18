# Leave out cloud / dawn / unregistered exposures, build one folder of links per stack.
# An exposure is dropped from BOTH its channels if either has stars < 0.5 x median
# or background > 1.9 x median (measured from the common registration, all/ALL_.seq).
import os, statistics as st
W = os.path.expanduser('~/NGC7000-work')
R, sel = [], []
for l in open(W + '/all/ALL_.seq'):
    if l.startswith('I '): sel.append(int(l.split()[2]))
    if l.startswith(('R0 ', 'R* ')):
        t = l.split(); R.append((float(t[5]), int(t[6])))     # background, stars
assert len(R) == 440 == len(sel)

def flags(start, n):
    r = R[start:start + n]
    mb = st.median(b for b, s in r if s > 0); ms = st.median(s for b, s in r if s > 0)
    return {k + 1 for k, (b, s) in enumerate(r)
            if not sel[start + k] or s < 0.5 * ms or b > 1.9 * mb}

drop = {'ha': flags(0, 100) | flags(220, 100), 'sii': flags(100, 120) | flags(320, 120)}
sets = {'Ha': (0, 100, 'ha'), 'SII': (100, 120, 'sii'), 'OIII_HaF': (220, 100, 'ha'), 'OIII_SIIF': (320, 120, 'sii')}
idx = {name: [start + k for k in range(1, n + 1) if k not in drop[run]] for name, (start, n, run) in sets.items()}
idx['OIII_all'] = idx['OIII_HaF'] + idx['OIII_SIIF']

def dateobs(p):
    with open(p, 'rb') as f:
        head = f.read(2880 * 4).decode('latin1')
    for i in range(0, len(head), 80):
        if head[i:i + 8] == 'DATE-OBS': return head[i + 10:i + 80].split("'")[1]

for name, ids in idx.items():
    d = f'{W}/all/sel_{name}'; os.makedirs(d, exist_ok=True)
    times = []
    for n, i in enumerate(ids, 1):
        src = f'{W}/all/r_ALL_{i:05d}.fit'
        times.append(dateobs(src))
        dst = f'{d}/{name}_{n:05d}.fit'
        if not os.path.lexists(dst): os.symlink(src, dst)
    exp = 190 if name == 'SII' or name == 'OIII_SIIF' else 180
    extra = '' if name == 'OIII_all' else f'  {len(ids) * exp / 3600:.2f} h'
    print(f'{name}: {len(ids)} frames, {len(set(times))} different exposures{extra}')
for run, d in drop.items():
    print('left out', run, len(d), sorted(d))
