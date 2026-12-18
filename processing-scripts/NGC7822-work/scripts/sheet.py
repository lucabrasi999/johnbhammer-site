import sys, os, cv2, numpy as np
# usage: sheet.py <out.jpg> <label=path> ... ; 2x2 grid, labelled, scaled so the sheet is 2000 px wide
out = sys.argv[1]; items = [a.split('=', 1) for a in sys.argv[2:]]
ims = [cv2.imread(p) for _, p in items]
h, w = ims[0].shape[:2]
cols = 2; rows = (len(ims)+1)//2
tw = int(os.environ.get('TW', 1000)); th = int(h*tw/w)
canvas = np.zeros((rows*th, cols*tw, 3), np.uint8)
for i, ((lab, _), im) in enumerate(zip(items, ims)):
    r, c = divmod(i, cols)
    t = cv2.resize(im, (tw, th), interpolation=cv2.INTER_AREA)
    cv2.putText(t, lab, (24, 70), cv2.FONT_HERSHEY_SIMPLEX, 1.3*tw/1000, (255, 255, 255), max(3, int(3*tw/1000)), cv2.LINE_AA)
    canvas[r*th:(r+1)*th, c*tw:(c+1)*tw] = t
cv2.imwrite(out, canvas, [cv2.IMWRITE_JPEG_QUALITY, 90])
print(out, canvas.shape)
