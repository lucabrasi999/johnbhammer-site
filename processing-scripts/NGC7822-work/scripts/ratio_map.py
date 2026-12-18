import numpy as np, os, cv2
from astropy.io import fits
W0 = os.path.expanduser('~/NGC7822-work')
cal = np.load(W0+'/scripts/cal.npz'); mul = cal['mul'].astype(np.float32)
d = fits.getdata(W0+'/fin_A/starless_dn.fits').astype(np.float32)-0.002
d = d[:, 24:-24, 24:-24]*mul[:, None, None]
sky = np.array([np.percentile(cv2.GaussianBlur(c, (0, 0), 6)[::4, ::4], 35) for c in d], np.float32)
d = d-sky[:, None, None]
s = 0.25
ds = np.stack([cv2.resize(c, None, fx=s, fy=s, interpolation=cv2.INTER_AREA) for c in d])
ds = np.stack([cv2.GaussianBlur(c, (0, 0), 3) for c in ds])
R, G, B = ds
gb_ = 0.5*(G+B)
ok = R > np.percentile(R, 55)
ratio = np.where(ok, gb_/np.maximum(R, 1e-9), np.nan)
lo, hi = np.nanpercentile(ratio, [3, 97]); print('ratio (G+B)/2R: p3 %.3f p50 %.3f p97 %.3f' % (lo, np.nanmedian(ratio), hi))
t = np.clip((ratio-lo)/(hi-lo), 0, 1); t[~ok] = 0
cm = cv2.applyColorMap((t*255).astype(np.uint8), cv2.COLORMAP_TURBO)
cm[~ok] = 0
# also the same for G/R and B/R separately
out = np.concatenate([cm, cv2.applyColorMap((np.clip((np.where(ok, B/np.maximum(R, 1e-9), 0)-0)/(np.nanpercentile(np.where(ok, B/np.maximum(R, 1e-9), np.nan), 97)), 0, 1)*255).astype(np.uint8), cv2.COLORMAP_TURBO)*ok[:, :, None]], axis=1)
P = '/Users/USER/Library/CloudStorage/OneDrive-Personal/_to_delete/NGC 7822 previews/ratio_maps.jpg'
h, w = out.shape[:2]; k = 2000/w
cv2.imwrite(P, cv2.resize(out, None, fx=k, fy=k, interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 88]); print(P, out.shape)
