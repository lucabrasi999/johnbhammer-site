import sys, cv2, numpy as np
def stats(p, blur=4.0, thr=45):
    im = cv2.imread(p)[..., ::-1].astype(np.float32)
    sm = cv2.GaussianBlur(im, (0, 0), blur); R, G, B = sm[..., 0], sm[..., 1], sm[..., 2]
    L = (R + G + B) / 3; neb = L > thr
    H = cv2.cvtColor(np.clip(sm, 0, 255).astype(np.uint8)[..., ::-1], cv2.COLOR_BGR2HSV)[..., 0].astype(np.float32) * 2
    grn = neb & (G > R * 1.1) & (G > B * 1.0)
    # teal-or-green gas: anything where green is at least as strong as red and blue is not far below green
    return dict(green_share=100 * grn.sum() / neb.sum(), rgb=[round(float(x[grn].mean())) for x in (R, G, B)],
                hue_med=float(np.median(H[grn])), teal_pct=100 * ((H[grn] >= 160) & (H[grn] < 200)).mean(),
                cyan_pct=100 * ((H[grn] >= 185) & (H[grn] < 200)).mean(), sky=float(np.median(L)))
if __name__ == '__main__':
    for p in sys.argv[1:]:
        s = stats(p, blur=float(4.0), thr=45); print(p.split('/')[-1], {k: (round(v, 1) if not isinstance(v, list) else v) for k, v in s.items()})
