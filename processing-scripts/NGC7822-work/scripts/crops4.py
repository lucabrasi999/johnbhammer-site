import sys, os, numpy as np, cv2
# usage: crops4.py <outdir> <label=path> ...   -> <label>_core.jpg, <label>_sky.jpg (900 px at 100%), <label>_full.jpg (1800 wide)
outdir = sys.argv[1]; os.makedirs(outdir, exist_ok=True)
core, star, sky = np.load(os.path.expanduser('~/NGC7822-work/crops.npy'))
for a in sys.argv[2:]:
    lab, p = a.split('=', 1)
    im = cv2.imread(p, cv2.IMREAD_COLOR); H, W = im.shape[:2]
    cv2.imwrite(f'{outdir}/{lab}_full.jpg', cv2.resize(im, (1800, int(H*1800/W)), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 90])
    for n, c in (('core', core), ('sky', sky)):
        half = 450; y, x = int(c[0]), int(c[1]); y0 = min(max(y-half, 0), H-2*half); x0 = min(max(x-half, 0), W-2*half)
        cv2.imwrite(f'{outdir}/{lab}_{n}.jpg', im[y0:y0+2*half, x0:x0+2*half], [cv2.IMWRITE_JPEG_QUALITY, 92])
    print(lab, 'ok')
