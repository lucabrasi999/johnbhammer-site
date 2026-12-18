import numpy as np, cv2, os
from scipy import ndimage
W = os.path.expanduser('~/NGC7822-work/out')
im = {v: cv2.imread(f'{W}/NGC7822_F_{v}.png', cv2.IMREAD_COLOR).astype(np.float32) for v in 'AB'}
H, Wd = im['A'].shape[:2]
def hp_noise(a, y0, y1, x0, x1):
    p = a[y0:y1, x0:x1].mean(2)
    hp = p - ndimage.gaussian_filter(p, 3)
    return 1.4826*np.median(np.abs(hp - np.median(hp))), p.mean()
# patches (y0,y1,x0,x1) in full-res pixels; chosen from the shared crop centres
regions = {
 'bright nebula (core crop, lower centre)': (2500, 2800, 3250, 3600),
 'faint nebula (sky crop, right)'          : (480, 700, 1250, 1450),
 'dark sky (sky crop, upper left)'          : (380, 560, 640, 800),
 'left arm nebula'                          : (1500, 1800, 700, 900),
}
print('region | mean A  mean B | hp-noise A  noise B  | noise A/B')
for k, (y0, y1, x0, x1) in regions.items():
    nA, mA = hp_noise(im['A'], y0, y1, x0, x1); nB, mB = hp_noise(im['B'], y0, y1, x0, x1)
    print(f'{k:42s} {mA:6.1f} {mB:6.1f} | {nA:6.2f} {nB:6.2f} | {nA/nB:5.2f}')
# overall star size on the finished pictures: FWHM from isolated mid-bright stars (green channel)
for v in 'AB':
    g = im[v][:, :, 1]
    sm = ndimage.gaussian_filter(g, 1.0)
    pk = (sm == ndimage.maximum_filter(sm, 21)) & (sm > 120) & (sm < 235)
    ys, xs = np.nonzero(pk); fw = []
    for y, x in zip(ys, xs):
        if 14 < y < H-14 and 14 < x < Wd-14:
            c = g[y-10:y+11, x-10:x+11]; c = c - np.percentile(c, 20)
            yy, xx = np.mgrid[-10:11, -10:11]
            m = np.clip(c, 0, None)*(np.hypot(yy, xx) < 8); s = m.sum()
            if s <= 0: continue
            cx = (m*xx).sum()/s; cy = (m*yy).sum()/s
            var_ = (m*((xx-cx)**2 + (yy-cy)**2)).sum()/s
            fw.append(2.355*np.sqrt(var_/2))
    print(v, 'finished-image star FWHM median %.2f px (n=%d)' % (np.median(fw), len(fw)))
