import numpy as np, cv2
from scipy import ndimage
D = '/Users/USER/Library/CloudStorage/OneDrive-Personal/Astrophotography/NGC 7822/Siril Dec 2026/'
P = '/Users/USER/Library/CloudStorage/OneDrive-Personal/_to_delete/NGC 7822 previews/'
files = {'A': 'NGC7822_AllNights_A_natural.png', 'D': 'NGC7822_AllNights_D_oxygen_teal.png'}
res = {}
for k, f in files.items():
    im = cv2.imread(D + f, cv2.IMREAD_COLOR); H, W = im.shape[:2]
    m = im[:, :, 2] >= 248
    lab, n = ndimage.label(m); sizes = ndimage.sum(m, lab, range(1, n+1)); big = np.argsort(sizes)[::-1][:3]
    print(k, 'frame', W, 'x', H, '| R>=248 px', int(m.sum()))
    for i in big:
        ys, xs = np.nonzero(lab == i+1)
        print('   patch %7d px  centre x %.0f%% y %.0f%% of frame  bbox x %d-%d y %d-%d' % (sizes[i], 100*xs.mean()/W, 100*ys.mean()/H, xs.min(), xs.max(), ys.min(), ys.max()))
    ys, xs = np.nonzero(lab == big[0]+1)
    res[k] = (im, (xs.min(), ys.min(), xs.max(), ys.max()))
# marked full view of D: outline the main R>=248 patch, and where the teal accent is strongest
im, (x0, y0, x1, y1) = res['D']; H, W = im.shape[:2]
f = 1800/W; v = cv2.resize(im, (1800, int(H*f)), interpolation=cv2.INTER_AREA)
pad = 40
cv2.rectangle(v, (int((x0-pad)*f), int((y0-pad)*f)), (int((x1+pad)*f), int((y1+pad)*f)), (255, 255, 255), 2)
cv2.putText(v, 'brightest gas, red channel at the top (R >= 248)', (int((x0-pad)*f)-330, int((y1+pad)*f)+34), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2, cv2.LINE_AA)
hsv = cv2.cvtColor(cv2.GaussianBlur(im, (0, 0), 3), cv2.COLOR_BGR2HSV)
teal = (hsv[:, :, 0] >= 75) & (hsv[:, :, 0] <= 110) & (hsv[:, :, 1] > 40) & (cv2.GaussianBlur(im.astype(np.float32).mean(2), (0, 0), 4) > 60)
t = ndimage.binary_closing(teal, iterations=10); lab, n = ndimage.label(t); sz = ndimage.sum(t, lab, range(1, n+1)); i = int(np.argmax(sz))
ys, xs = np.nonzero(lab == i+1)
print('largest teal/cyan region in D: %d px, centre x %.0f%% y %.0f%%' % (sz[i], 100*xs.mean()/W, 100*ys.mean()/H))
cv2.rectangle(v, (int(xs.min()*f), int(ys.min()*f)), (int(xs.max()*f), int(ys.max()*f)), (255, 255, 0), 2)
cv2.putText(v, 'teal accent', (int(xs.min()*f), int(ys.min()*f)-10), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 0), 2, cv2.LINE_AA)
cv2.imwrite(P + 'D_marked_core.jpg', v, [cv2.IMWRITE_JPEG_QUALITY, 90])
# 100% crop of that patch from A and D side by side
cx, cy = (x0+x1)//2, (y0+y1)//2; h = 360
def crop(im): 
    y = min(max(cy-h, 0), im.shape[0]-2*h); x = min(max(cx-h, 0), im.shape[1]-2*h); return im[y:y+2*h, x:x+2*h]
pair = np.concatenate([crop(res['A'][0]), crop(res['D'][0])], axis=1)
cv2.putText(pair, 'A', (20, 50), cv2.FONT_HERSHEY_SIMPLEX, 1.5, (255, 255, 255), 3, cv2.LINE_AA); cv2.putText(pair, 'D', (2*h+20, 50), cv2.FONT_HERSHEY_SIMPLEX, 1.5, (255, 255, 255), 3, cv2.LINE_AA)
cv2.imwrite(P + 'A_D_core_100pct.jpg', pair, [cv2.IMWRITE_JPEG_QUALITY, 92])
print('done')
