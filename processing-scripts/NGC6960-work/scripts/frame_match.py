import os, numpy as np
from astropy.io import fits
from astropy.wcs import WCS
W0 = os.path.expanduser('~/NGC6960-work')
wm = WCS(fits.Header.fromstring(open(W0 + '/wcs_all.hdr').read())); wu = WCS(fits.Header.fromstring(open(W0 + '/wcs_user.hdr').read()))
Hm, Wm, Hu, Wu = 3310, 5783, 3327, 4988
pts = np.array([[0, 0], [Wu - 1, 0], [0, Hu - 1], [Wu - 1, Hu - 1], [(Wu - 1) / 2, (Hu - 1) / 2]], float)
sky = wu.all_pix2world(pts, 0); mx, my = wm.all_world2pix(sky[:, 0], sky[:, 1], 0)
md = np.c_[mx, Hm - 1 - my]      # my stack in displayed (top-down) orientation
print('user pixel -> my displayed pixel offset (dx, dy):'); print(np.round(md - pts, 1))
print('my stack displayed size', Wm, 'x', Hm, '| user', Wu, 'x', Hu)
dx, dy = np.median((md - pts)[:, 0]), np.median((md - pts)[:, 1])
print('median offset', round(dx, 1), round(dy, 1))
# overlap of user frame inside my stack, in user coordinates
x0, y0 = max(0, -dx), max(0, -dy); x1, y1 = min(Wu, Wm - dx), min(Hu, Hm - dy)
print('user frame covered by my stack: x %.0f-%.0f  y %.0f-%.0f  -> %.0f x %.0f px' % (x0, x1, y0, y1, x1 - x0, y1 - y0))
