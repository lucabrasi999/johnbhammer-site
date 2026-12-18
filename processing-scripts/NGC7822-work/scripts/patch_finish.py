import os
W=os.path.expanduser('~/NGC7822-work')
s=open(W+'/scripts/finish_veil.py').read()
def rep(a,b,count=1):
    global s
    assert s.count(a)>=1, a
    s=s.replace(a,b)
rep("W0 = os.path.expanduser('~/NGC6960-work')","W0 = os.path.expanduser('~/NGC7822-work')")
rep("ap.add_argument('starless'); ap.add_argument('outdir')","ap.add_argument('starless'); ap.add_argument('outdir'); ap.add_argument('--indir', required=True)")
rep("Y0, Y1, X0, X1 = 4, 3228, 722, 5710","M_ = 24   # trim the stack edges")
rep("d = np.ascontiguousarray(d[:, Y0:Y1, X0:X1])","d = np.ascontiguousarray(d[:, M_:-M_, M_:-M_])")
rep("comb, sl_raw, sl = load(W0 + '/fin/comb_ped.fit'), load(W0 + '/fin/starless_comb_ped.fit'), load(a.starless)","comb, sl_raw, sl = load(a.indir + '/comb_ped.fit'), load(a.indir + '/starless_comb_ped.fit'), load(a.starless)")
rep("cal = np.load(W0 + '/cal.npz')","cal = np.load(W0 + '/scripts/cal.npz')")
rep("T = np.load(W0 + '/cal2.npz')","T = np.load(W0 + '/scripts/cal2.npz')")
rep("'%s/NGC6960_%s%s.%s'","'%s/NGC7822_%s%s.%s'")
open(W+'/scripts/finish_7822.py','w').write(s); print('patched ok')

# gradient removal + pedestal, same algorithm as prep_linear.py (polynomial through sigma-clipped low block levels)
p=open(W+'/scripts/prep_linear.py').read()
p=p.replace("W0 = os.path.expanduser('~/NGC6960-work')","W0 = os.path.expanduser('~/NGC7822-work')\nimport sys\nV = sys.argv[1]")
p=p.replace("d = fits.getdata(W0 + '/stack_all.fit').astype(np.float32)","d = fits.getdata(W0 + '/stack_%s.fit' % V).astype(np.float32)")
p=p.replace("np.save(W0 + '/lin.npy', out)","os.makedirs(W0 + '/fin_' + V, exist_ok=True)\nfits.writeto(W0 + '/fin_%s/comb_ped.fit' % V, (out + 0.002).astype(np.float32), overwrite=True)\nprint('comb_ped min %.5f max %.4f' % ((out + 0.002).min(), (out + 0.002).max()))")
assert 'stack_%s' in p and 'fin_' in p
open(W+'/scripts/prep_7822.py','w').write(p); print('prep ok')
