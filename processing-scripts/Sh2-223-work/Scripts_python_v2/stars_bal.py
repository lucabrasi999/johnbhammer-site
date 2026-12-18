import sys, warnings; warnings.simplefilter('ignore'); sys.path.insert(0,'.')
from common import *
O = W + '/Proc_v3/out'
s = read_fits(O + '/UVIR_stars_only_lin.fit')[0][:, 24:24+2799, 12:12+2833].astype(np.float32)
lum = s.mean(0); sel = lum > 0.02
fl = [float(s[i][sel].sum()) for i in range(3)]; print('star flux R,G,B', fl)
sc = np.array([fl[1]/fl[0], 1.0, fl[1]/fl[2]], np.float32); print('balance factors', sc)
s = s * sc[:, None, None]
l = s.mean(0); beta = 250.0
ls = np.arcsinh(beta * np.clip(l, 0, None)) / np.arcsinh(beta)
ratio = np.clip(s / np.clip(l, 1e-4, None)[None], 0, 3); ratio = 1 + 1.2 * (ratio - 1)
out = np.clip(ls[None] * ratio, 0, 1).astype(np.float32)
write_fits(O + '/UVIR_stars_balanced_st.fit', out); print('stars written', out.shape, 'max', out.max(), 'n>0.5', int((out.mean(0) > 0.5).sum()))
