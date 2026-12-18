import sys, numpy as np, cv2, os
W0 = os.path.expanduser('~/NGC7822-work/'); P = '/Users/USER/Library/CloudStorage/OneDrive-Personal/_to_delete/NGC 7822 previews/'
v = sys.argv[1]
base = {'A': 'out/NGC7822_F_A.png', 'D': 'out4/NGC7822_D_full.png'}[v]
items = [('now', base)] + [('knee 0.%d' % k, 'out5/NGC7822_%s_k%d.png' % (v, k)) for k in (70, 55, 40, 25)]
cx, cy, h = 3370, 2550, 300           # centre of the pinned patch, 600 px square at 100%
tiles = []
for lab, p in items:
    im = cv2.imread(W0+p)[cy-h:cy+h, cx-h:cx+h].copy()
    cv2.putText(im, v + ' ' + lab, (14, 40), cv2.FONT_HERSHEY_SIMPLEX, 1.1, (255, 255, 255), 3, cv2.LINE_AA)
    tiles.append(im)
row1 = np.concatenate(tiles[:3], axis=1); row2 = np.concatenate(tiles[3:] + [np.zeros_like(tiles[0])], axis=1)
cv2.imwrite(P + 'patch_strip_%s.jpg' % v, np.concatenate([row1, row2], axis=0), [cv2.IMWRITE_JPEG_QUALITY, 92])
print('ok')
