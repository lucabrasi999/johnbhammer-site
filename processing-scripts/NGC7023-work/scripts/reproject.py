import os, sys, numpy as np, cv2, warnings
from astropy.io import fits
from astropy.wcs import WCS
warnings.filterwarnings('ignore')
W0 = os.path.expanduser('~/NGC7023-work')
oct_ = fits.getdata(W0 + '/stack_oct.fit').astype(np.float32)
_, H, W = oct_.shape
wo = WCS(fits.Header.fromstring(open(W0 + '/wcs_oct.hdr').read()))
wa = WCS(fits.Header.fromstring(open(W0 + '/wcs_aug.hdr').read()))
step = 32
xs = np.arange(0, W + step, step, dtype=float); ys = np.arange(0, H + step, step, dtype=float)
gx, gy = np.meshgrid(xs, ys)
sky = wo.all_pix2world(np.c_[gx.ravel(), gy.ravel()], 0)
ap = wa.all_world2pix(sky, 0)
mx = ap[:, 0].reshape(gx.shape).astype(np.float32); my = ap[:, 1].reshape(gx.shape).astype(np.float32)
# upsample the smooth mapping to full resolution (grid node k sits at pixel k*step)
fx = cv2.resize(mx, (len(xs) * step, len(ys) * step), interpolation=cv2.INTER_LINEAR)
fy = cv2.resize(my, (len(xs) * step, len(ys) * step), interpolation=cv2.INTER_LINEAR)
# cv2.resize maps by pixel centres; correct for the half-step offset by resampling at exact coords instead
from scipy.ndimage import map_coordinates
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
ci = xx / step; cj = yy / step
mapx = map_coordinates(mx, [cj, ci], order=1).astype(np.float32)
mapy = map_coordinates(my, [cj, ci], order=1).astype(np.float32)
del fx, fy, xx, yy, ci, cj
for name in ('A18', 'A19'):
    a = fits.getdata(W0 + '/stack_%s.fit' % name).astype(np.float32)
    Ha, Wa = a.shape[1:]
    out = np.stack([cv2.remap(c, mapx, mapy, cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_CONSTANT, borderValue=0) for c in a])
    ones = np.ones((Ha, Wa), np.float32)
    m = cv2.remap(ones, mapx, mapy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
    mask = m > 0.999
    mask = cv2.erode(mask.astype(np.uint8), np.ones((9, 9), np.uint8)).astype(bool)   # drop Lanczos edge ringing
    out[:, ~mask] = 0
    np.save(W0 + '/%s_on_oct.npy' % name, out)
    np.save(W0 + '/%s_mask.npy' % name, mask)
    print(name, 'coverage %.1f%% of October frame' % (100 * mask.mean()), 'bbox rows', np.where(mask.any(1))[0][[0, -1]], 'cols', np.where(mask.any(0))[0][[0, -1]])
