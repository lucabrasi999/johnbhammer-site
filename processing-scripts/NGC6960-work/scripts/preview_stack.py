import sys, os, numpy as np, cv2
from astropy.io import fits
src, out = sys.argv[1], sys.argv[2]
d = fits.getdata(src).astype(np.float32); _, H, W = d.shape
print('shape', d.shape, 'p1/p50/p99.9 per channel', [np.percentile(c[::4, ::4], [1, 50, 99.9]).round(5).tolist() for c in d])
x = d.copy()
for c in range(3): x[c] -= np.percentile(x[c][::4, ::4], 2)
mul = np.array([3.0, 1.0, 1.1], np.float32)[:, None, None]   # rough white balance for a look only
x = np.clip(x * mul, 0, None)
k = 80.0; sc = np.percentile(x[1][::4, ::4], 99.5)
y = np.arcsinh(k * x / sc) / np.arcsinh(k)
y = np.clip(y, 0, 1)[:, ::-1, :]               # FITS bottom-up -> top-down
img = (y.transpose(1, 2, 0)[:, :, ::-1] * 255).astype(np.uint8)
s = 1800 / W
img = cv2.resize(img, (1800, int(H * s)), interpolation=cv2.INTER_AREA)
cv2.imwrite(out, img, [cv2.IMWRITE_JPEG_QUALITY, 90])
