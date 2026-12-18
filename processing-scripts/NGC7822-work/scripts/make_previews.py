import sys, os, numpy as np, cv2
from scipy import ndimage
tag = sys.argv[1]            # A or B
outdir = sys.argv[2]
os.makedirs(outdir, exist_ok=True)
src = os.path.expanduser(f'~/NGC7822-work/out/NGC7822_F_{tag}.png')
im = cv2.imread(src, cv2.IMREAD_COLOR)          # BGR 8-bit
H, W = im.shape[:2]
# full-frame preview
s = 1800 / W
cv2.imwrite(f'{outdir}/{tag}_full.jpg', cv2.resize(im, (1800, int(H*s)), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 90])
# fixed crop locations (shared by A and B so they can be compared): chosen from A's own analysis
lum = im.astype(np.float32).mean(2)
sm = ndimage.gaussian_filter(lum, 25)
if tag == 'A' or not os.path.exists(os.path.expanduser('~/NGC7822-work/crops.npy')):
    # bright nebula core = max of heavily smoothed luminance (stars are smoothed away)
    sm2 = ndimage.gaussian_filter(lum, 40)
    y, x = np.unravel_index(np.argmax(sm2[200:-200, 200:-200]), sm2[200:-200, 200:-200].shape)
    core = (y+200, x+200)
    # brightest compact star (ignoring edges)
    st = ndimage.gaussian_filter(lum, 2)
    y2, x2 = np.unravel_index(np.argmax(st[200:-200, 200:-200]), st[200:-200, 200:-200].shape)
    star = (y2+200, x2+200)
    # faint region: darkest-ish 25% area, sample a low-signal place away from edges (noise view)
    sky = (int(H*0.15), int(W*0.20))
    np.save(os.path.expanduser('~/NGC7822-work/crops.npy'), np.array([core, star, sky]))
core, star, sky = np.load(os.path.expanduser('~/NGC7822-work/crops.npy'))
def crop(c, n, half=450):
    y, x = int(c[0]), int(c[1])
    y0 = min(max(y-half, 0), H-2*half); x0 = min(max(x-half, 0), W-2*half)
    cv2.imwrite(f'{outdir}/{tag}_{n}.jpg', im[y0:y0+2*half, x0:x0+2*half], [cv2.IMWRITE_JPEG_QUALITY, 92])
crop(core, 'core'); crop(star, 'star'); crop(sky, 'sky')
print(tag, 'size', W, H, 'core', core, 'star', star, 'sky', sky)
