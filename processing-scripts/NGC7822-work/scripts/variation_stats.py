import sys, numpy as np, cv2
from scipy import ndimage
for a in sys.argv[1:]:
    lab, p = a.split('=', 1)
    im = cv2.imread(p, cv2.IMREAD_COLOR); H, W = im.shape[:2]; f = im.astype(np.float32)
    g = f[:, :, 1]; sm = ndimage.gaussian_filter(g, 1.0)
    pk = (sm == ndimage.maximum_filter(sm, 21)) & (sm > 120) & (sm < 235)
    ys, xs = np.nonzero(pk); fw = []
    for y, x in zip(ys, xs):
        if 14 < y < H-14 and 14 < x < W-14:
            c = g[y-10:y+11, x-10:x+11]; c = c-np.percentile(c, 20)
            yy, xx = np.mgrid[-10:11, -10:11]; m = np.clip(c, 0, None)*(np.hypot(yy, xx) < 8); s = m.sum()
            if s <= 0: continue
            cx = (m*xx).sum()/s; cy = (m*yy).sum()/s
            fw.append(2.355*np.sqrt((m*((xx-cx)**2+(yy-cy)**2)).sum()/s/2))
    # nebula pixels = smoothed luminance above 60; hue share in teal/cyan (HSV hue 75-105 in OpenCV's 0-180 scale) and in red
    sml = cv2.GaussianBlur(f.mean(2), (0, 0), 4); neb = sml > 60
    hsv = cv2.cvtColor(cv2.GaussianBlur(im, (0, 0), 3), cv2.COLOR_BGR2HSV)
    h = hsv[:, :, 0].astype(np.int32); sat = hsv[:, :, 1]
    teal = neb & (h >= 75) & (h <= 110) & (sat > 40)
    print('%s: star FWHM %.2f px (n=%d) | nebula px %.1f%% of frame | teal/cyan share of nebula %.2f%% | sky median %s' % (
        lab, np.median(fw), len(fw), 100*neb.mean(), 100*teal.sum()/max(neb.sum(), 1), np.median(f[::8, ::8].reshape(-1, 3), 0)[::-1].round(1)))
