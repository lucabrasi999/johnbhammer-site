import sys, numpy as np, cv2, os
src, dst = sys.argv[1], sys.argv[2]
k = float(sys.argv[3]) if len(sys.argv) > 3 else 400
d = np.load(src)
H, W = d.shape[1:]
s = 1800 / W
sm = np.stack([cv2.resize(c, (int(W * s), int(H * s)), interpolation=cv2.INTER_AREA) for c in d])
hi = np.percentile(sm[1], 99.7)
x = np.clip(sm / hi, 0, None)
im = np.arcsinh(x * k) / np.arcsinh(k)
im = np.clip(im, 0, 1)[:, ::-1, :].transpose(1, 2, 0)[:, :, ::-1]
cv2.imwrite(dst, (im * 255).astype(np.uint8))
print('median', [float(np.median(c)) for c in sm], 'p99.7 G', hi)
