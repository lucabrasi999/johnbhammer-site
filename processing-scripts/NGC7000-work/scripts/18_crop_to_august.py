#!/usr/bin/env python3
"""Put a finished picture into the framing of "August 16 Result" (2581x2581).
Transform measured from 45 matched stars: our picture maps to August by rotating
0.805 deg, scale 0.9992, shift (-184.7, -161.9) px (x right, y down).
Run from the work folder, then run crop_aug/crop.ssf with siril-cli."""
import numpy as np
from astropy.io import fits
from scipy.ndimage import map_coordinates
from skimage.transform import SimilarityTransform

import sys
NAME = sys.argv[1] if len(sys.argv) > 1 else 'NGC7000_deeper_red_softcore'
T = SimilarityTransform(scale=0.9992, rotation=np.radians(0.805), translation=(-184.7, -161.9))
M = np.linalg.inv(T.params)
yy, xx = np.mgrid[0:2581, 0:2581].astype(float)
xin = M[0, 0] * xx + M[0, 1] * yy + M[0, 2]
yin = M[1, 0] * xx + M[1, 1] * yy + M[1, 2]
src = fits.getdata(f'results/{NAME}_final.fit').astype(np.float32)[:, ::-1, :]   # top row first
print('input area used: x %.0f-%.0f, y %.0f-%.0f of %d' % (xin.min(), xin.max(), yin.min(), yin.max(), src.shape[1]))
out = np.stack([map_coordinates(c, [yin, xin], order=3, mode='nearest') for c in src]).clip(0, 1)
with open(f'crop_aug/{NAME}_aug_crop.fit', 'wb') as fh:
    fits.PrimaryHDU(out[:, ::-1, :].astype(np.float32)).writeto(fh)
root = '/Users/USER/NGC7000-work'
dest = f'{root}/results/{NAME}_aug_crop_final'
open('crop_aug/crop.ssf', 'w').write('\n'.join([
    'requires 1.4.0', 'set32bits', 'setext fit', f'cd {root}/crop_aug', f'load {NAME}_aug_crop',
    f'save {dest}', f'savetif {dest}', f'savepng {dest}', f'savejpg {dest} 95', 'close']) + '\n')
