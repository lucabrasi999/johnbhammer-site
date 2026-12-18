import cv2, numpy as np, os
from astropy.io import fits
p = os.path.expanduser('~/Library/CloudStorage/OneDrive-Personal/Astrophotography/NGC 6960/Processed Pictures/NGC 6960 Recomposed.tif')
im = cv2.imread(p, cv2.IMREAD_UNCHANGED); print(im.shape, im.dtype)
rgb = im[:, :, :3][:, :, ::-1].astype(np.float32).transpose(2, 0, 1) / 255.0
fits.writeto(os.path.expanduser('~/NGC6960-work/user_recomposed_view.fit'), np.ascontiguousarray(rgb), overwrite=True)
print('alpha min', im[:, :, 3].min() if im.shape[2] == 4 else 'none')
