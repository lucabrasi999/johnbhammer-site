import numpy as np, os, cv2
from astropy.io import fits
W0 = os.path.expanduser('~/NGC7822-work')
cal = np.load(W0+'/scripts/cal.npz'); mul = cal['mul'].astype(np.float32); Mx = cal['M'].astype(np.float32)
print('mul', mul.round(3)); print('Mx\n', Mx.round(3))
d = fits.getdata(W0+'/fin_A/starless_dn.fits').astype(np.float32)-0.002
d = d[:, 24:-24, 24:-24]*mul[:, None, None]
sky = np.array([np.percentile(cv2.GaussianBlur(c, (0, 0), 6)[::4, ::4], 35) for c in d], np.float32)
d = d-sky[:, None, None]
y = np.einsum('ij,jyx->iyx', Mx, d)
def bins(x, b=48):
    H, W = x.shape[1:]; H2, W2 = H//b*b, W//b*b
    return x[:, :H2, :W2].reshape(3, H2//b, b, W2//b, b).mean((2, 4))
for nm, arr in (('white-balanced camera', d), ('camera matrix applied', y)):
    B = bins(arr)
    R, G, Bl = B
    ok = R > np.percentile(R, 60)
    for lbl, m in (('nebula (R above 60th pct of blocks)', ok), ('bright (R above 90th pct)', R > np.percentile(R, 90)), ('faint (R 40-60th pct)', (R > np.percentile(R, 40)) & (R < np.percentile(R, 60)))):
        g = G[m]/R[m]; b = Bl[m]/R[m]; gb_ = 0.5*(G[m]+Bl[m])/R[m]
        print('%-24s %-38s n=%5d  G/R p5/50/95 %.2f %.2f %.2f | B/R %.2f %.2f %.2f | (G+B)/2R spread (p95-p5)/median %.2f' % (
            nm, lbl, m.sum(), *np.percentile(g, [5, 50, 95]), *np.percentile(b, [5, 50, 95]), (np.percentile(gb_, 95)-np.percentile(gb_, 5))/np.median(gb_)))
# how much of the G/R variation is real structure rather than noise: compare 48-px blocks with a 2x-binned 96-px version of the same map
B48 = bins(y, 48); R, G = B48[0], B48[1]; m = R > np.percentile(R, 70)
rg = (G/np.maximum(R, 1e-9)); rgs = cv2.GaussianBlur(rg.astype(np.float32), (0, 0), 1.5)
noise_part = np.std(rg[m]-rgs[m]); total = np.std(rg[m]); print('G/R block scatter total %.3f ; of which pixel-scale (noise-like) %.3f ; smooth structure %.3f' % (total, noise_part, np.sqrt(max(total**2-noise_part**2, 0))))
# correlation of G with R after removing the mean ratio (does G follow R exactly?)
print('corr(G,R) blocks nebula: %.3f  corr(B,R): %.3f  corr(G,B): %.3f' % (np.corrcoef(R[m], G[m])[0, 1], np.corrcoef(R[m], B48[2][m])[0, 1], np.corrcoef(G[m], B48[2][m])[0, 1]))
# residual maps: G minus (median ratio)*R -> structure that does not follow R
k = np.median(G[m]/R[m]); res = G-k*R; k2 = np.median(B48[2][m]/R[m]); resb = B48[2]-k2*R
print('residual after scaling to R (G): std %.2e vs G std %.2e (fraction %.2f); (B): %.2e vs %.2e (%.2f)' % (res[m].std(), G[m].std(), res[m].std()/G[m].std(), resb[m].std(), B48[2][m].std(), resb[m].std()/B48[2][m].std()))
# spatial coherence of the residual: correlation between residual map and its 1-block shift (noise would be ~0)
r_ = res.copy(); sh = np.roll(r_, 1, 1); mm = m & np.roll(m, 1, 1)
print('residual G autocorrelation (1 block): %.3f' % np.corrcoef(r_[mm], sh[mm])[0, 1])
r2 = resb.copy(); sh2 = np.roll(r2, 1, 1); print('residual B autocorrelation (1 block): %.3f' % np.corrcoef(r2[mm], sh2[mm])[0, 1])
