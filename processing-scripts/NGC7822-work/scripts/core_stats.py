import sys, numpy as np, cv2
from scipy import ndimage
# usage: core_stats.py label=path ...  -> how much of the bright gas sits at the top of the red channel, and how much structure is left there
core = np.load('/Users/USER/NGC7822-work/crops.npy')[0]
for a in sys.argv[1:]:
    lab, p = a.split('=', 1)
    im = cv2.imread(p, cv2.IMREAD_COLOR).astype(np.float32); R = im[:, :, 2]; G = im[:, :, 1]; B = im[:, :, 0]
    H, W = R.shape
    for thr in (240, 248):
        m = R >= thr
        lab_, n = ndimage.label(m); sizes = ndimage.sum(m, lab_, range(1, n+1)) if n else [0]
        print('%s R>=%d: %7d px (%.2f%% of frame), largest connected patch %d px' % (lab, thr, m.sum(), 100*m.mean(), max(sizes)))
    y, x = int(core[0]), int(core[1]); c = R[y-450:y+450, x-450:x+450]
    hp = c - cv2.GaussianBlur(c, (0, 0), 6)
    bright = cv2.GaussianBlur(c, (0, 0), 6) > 235
    print('%s core crop: %.1f%% of pixels have smoothed R>235; local R std there %.2f (vs %.2f in the rest of the crop)' % (lab, 100*bright.mean(), hp[bright].std() if bright.any() else 0, hp[~bright].std()))
