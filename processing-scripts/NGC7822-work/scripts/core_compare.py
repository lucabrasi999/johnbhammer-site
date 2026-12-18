import numpy as np, cv2, os
from scipy import ndimage
W0 = os.path.expanduser('~/NGC7822-work/')
base = {'A': 'out/NGC7822_F_A.png', 'D': 'out4/NGC7822_D_full.png'}
x0, x1, y0, y1 = 3174, 3561, 2373, 2719
def lumf(im): return im[:, :, 2]*0.2126 + im[:, :, 1]*0.7152 + im[:, :, 0]*0.0722
for v in 'AD':
    b = cv2.imread(W0+base[v]).astype(np.float32); lb = lumf(b)
    patch = cv2.GaussianBlur(b[:, :, 2], (0, 0), 6) > 235      # baseline's pinned region
    patch_d = cv2.dilate(patch.astype(np.uint8), np.ones((121, 121), np.uint8)) > 0
    def hp(im, m): 
        l = lumf(im); h = l - cv2.GaussianBlur(l, (0, 0), 6); return h[m].std()
    print(v, 'baseline (knee 0.82): R>=248 %.3f%% | pinned region %d px | local luminance std there %.2f | R mean %.1f' % (100*(b[:, :, 2] >= 248).mean(), patch.sum(), hp(b, patch), b[:, :, 2][patch].mean()))
    for k in (70, 55, 40, 25):
        im = cv2.imread(W0+'out5/NGC7822_%s_k%d.png' % (v, k)).astype(np.float32); l = lumf(im)
        d = np.abs(im-b).max(2)
        outside = ~patch_d
        mean_in = (lumf(im)[patch].mean()-lb[patch].mean())
        print('   knee 0.%d: R>=248 %.3f%% | local lum std in region %.2f | region mean lum change %+.1f | outside the region: %.2f%% of frame changed >3 levels, max change %.0f, mean change in nebula %.2f' % (
            k, 100*(im[:, :, 2] >= 248).mean(), hp(im, patch), mean_in, 100*((d > 3) & outside).mean(), d[outside].max(), (lumf(im)-lb)[outside & (lb > 60)].mean()))
