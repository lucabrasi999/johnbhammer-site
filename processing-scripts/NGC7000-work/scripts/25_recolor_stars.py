#!/usr/bin/env python3
"""Give every star its measured, Sun-referenced (G2V) color while keeping the brightness of each star
pixel. Color comes from the linear (unstretched) UV/IR data with the local background removed, one color
per star. Pixels away from stars are left exactly as they were. The nebula layer is not touched.
Writes proc/stars_cal.fit."""
import numpy as np, io, argparse
from scipy import ndimage
from skimage.segmentation import watershed
from skimage.feature import peak_local_max
from astropy.io import fits
from astropy.wcs import WCS

ap = argparse.ArgumentParser()
ap.add_argument('--warm', type=float, default=0.0, help='0 = calibrated; 1 = warmer (hot stars stay blue-white)')
ap.add_argument('--out', default='proc/stars_cal.fit')
args = ap.parse_args()
GAIN = np.array([1.036, 1.0, 1.238])           # makes Sun-like stars neutral (24_solar_star_check.py)
OFF = np.array([0.004884, 0.006309, 0.004418])  # sky level per channel
LUMA = np.array([0.299, 0.587, 0.114], np.float32)[:, None, None]
luma = lambda x: (x*LUMA).sum(0)

old = fits.getdata('proc/stars_nogreen.fit').astype(np.float32)   # current star layer
raw = fits.getdata('proc/uv_gx.fit').astype(np.float64)
lin = (raw - OFF[:, None, None])*GAIN[:, None, None]
lo = luma(old)

# one region per star
mask = lo > 0.015
pk = peak_local_max(ndimage.gaussian_filter(lo, 0.8), min_distance=3, threshold_abs=0.03, exclude_border=False)
markers = np.zeros(lo.shape, np.int32)
markers[pk[:, 0], pk[:, 1]] = np.arange(1, len(pk)+1)
seg = watershed(-lo, markers, mask=mask)
n = len(pk); ids = np.arange(1, n+1)

# background under the stars, filled in from the pixels around them
hole = ndimage.binary_dilation(mask, iterations=2)
good = (~hole).astype(np.float64)
bg = np.empty_like(lin)
for c in range(3):
    acc = None
    for sig in (5, 14, 40):
        num = ndimage.gaussian_filter(lin[c]*good, sig); den = ndimage.gaussian_filter(good, sig)
        est = num/np.maximum(den, 1e-9)
        if acc is None: acc, have = est.copy(), den > 0.2
        else:
            fill = ~have & (den > (0.05 if sig < 40 else 0)); acc[fill] = est[fill]; have |= fill
    bg[c] = acc
star = lin - bg

# flux per star and channel, leaving out saturated pixels
ok = (raw.max(0) < 0.7)
segok = np.where(ok, seg, 0)
flux = np.stack([ndimage.sum_labels(star[c], segok, ids) for c in range(3)], 1)
npix = ndimage.sum_labels(ok.astype(float), segok, ids)
noise = 1.4826*np.median(np.abs(star[1][~hole] - np.median(star[1][~hole])))
snr = flux[:, 1]/(noise*np.sqrt(np.maximum(npix, 1)))
good_star = (flux[:, 1] > 0) & (npix >= 3)
# natural star color sequence, fitted to unsaturated catalog stars in this picture (balanced linear data)
ra, dec, gmag, bprp = np.loadtxt('spcc/gaia_colors.csv', delimiter=',', skiprows=1, unpack=True)
cx, cy = WCS(fits.getheader('spcc/uv_wcs.fit'), naxis=2).all_world2pix(ra, dec, 0)
H, W = lo.shape
oy, ox = np.mgrid[-14:15, -14:15]; rr = np.hypot(ox, oy); apd, ann = rr <= 4.5, (rr >= 8) & (rr <= 14)
meas = []
for xi, yi, c in zip(cx, cy, bprp):
    ix, iy = int(round(xi)), int(round(yi))
    if not (15 <= ix < W-15 and 15 <= iy < H-15): continue
    cut = lin[:, iy-14:iy+15, ix-14:ix+15]
    if raw[:, iy-4:iy+5, ix-4:ix+5].max() > 0.7: continue
    f = (cut[:, apd] - np.median(cut[:, ann], axis=1)[:, None]).sum(1)
    if (f > 0).all(): meas.append((c, f[0]/f[1], f[2]/f[1]))
meas = np.array(meas)
edges = [-0.4, 0.0, 0.3, 0.6, 0.95, 1.25, 1.6, 2.1, 3.5]
node = np.array([(np.median(meas[s_, 0]), np.median(meas[s_, 1]), np.median(meas[s_, 2]))
                 for s_ in ((meas[:, 0] >= a_) & (meas[:, 0] < b_) for a_, b_ in zip(edges[:-1], edges[1:])) if s_.sum() >= 8])
node_bp = node[:, 0]
node_rg = np.maximum.accumulate(node[:, 1])          # redder stars: more red,
node_bg = np.minimum.accumulate(node[:, 2])          # less blue
node_br = np.log(node_bg/node_rg)                    # measured colors are still read on the calibrated scale
h_ = np.interp(node_bp, [0.2, 0.8], [0.25, 1.0])     # hot stars take only a quarter of the warming
node_rg = node_rg*(1 + 0.10*args.warm*h_)
node_bg = node_bg*(1 - 0.13*args.warm*h_)
print('color sequence  BP-RP ', node_bp.round(2)); print('                R/G   ', node_rg.round(3)); print('                B/G   ', node_bg.round(3))
by_bprp = lambda c: (np.interp(c, node_bp, node_rg), np.interp(c, node_bp, node_bg))

# each star: its measured blue/red ratio, placed on that sequence
usable = good_star & (flux[:, 0] > 0) & (flux[:, 2] > 0)
br = np.where(usable, np.log(np.where(usable, flux[:, 2], 1)/np.where(usable, flux[:, 0], 1)), 0.0)
w = np.where(usable, np.clip((snr - 3)/12, 0, 1), 0.0)   # very faint stars: ease toward white instead of noise
br = br*w
rg = np.interp(br, node_br[::-1], node_rg[::-1]); bgr = np.interp(br, node_br[::-1], node_bg[::-1])
colors = np.ones((n+1, 3), np.float32); colors[1:, 0] = rg; colors[1:, 2] = bgr

# bright or overexposed stars: catalog color instead (Deneb, A2 supergiant, is too bright for the query)
dra, ddec = 310.35798, 45.28034
dx, dy = WCS(fits.getheader('spcc/uv_wcs.fit'), naxis=2).all_world2pix(dra, ddec, 0)
bright = [(float(dx), float(dy), 0.15, 110)]
for xi, yi, c, gm in zip(cx, cy, bprp, gmag):
    ix, iy = int(round(xi)), int(round(yi))
    if not (0 <= ix < W and 0 <= iy < H): continue
    sat = raw[:, max(iy-3, 0):iy+4, max(ix-3, 0):ix+4].max() > 0.7
    if sat or gm < 7:
        bright.append((float(xi), float(yi), float(c), 36 if gm < 3.5 else 16 if gm < 5.5 else 9))
gy_, gx_ = np.mgrid[0:H, 0:W]
col = np.moveaxis(colors[seg], -1, 0)
col = np.stack([ndimage.gaussian_filter(np.where(seg > 0, col[c], 0), 0.7) for c in range(3)])
wsum = ndimage.gaussian_filter((seg > 0).astype(np.float32), 0.7)
col = np.where(wsum > 0.05, col/np.maximum(wsum, 1e-6), 1.0).astype(np.float32)
inbright = np.zeros(lo.shape, np.float32)
for bx, by, c, R in sorted(bright, key=lambda b_: -b_[3]):
    x0, x1 = max(int(bx)-R, 0), min(int(bx)+R+1, W); y0, y1 = max(int(by)-R, 0), min(int(by)+R+1, H)
    r_ = np.hypot(gx_[y0:y1, x0:x1]-bx, gy_[y0:y1, x0:x1]-by)
    a_ = np.clip((R - r_)/(0.25*R), 0, 1).astype(np.float32)
    rgc, bgc = by_bprp(c)
    for k_, v_ in ((0, rgc), (1, 1.0), (2, bgc)):
        col[k_, y0:y1, x0:x1] = col[k_, y0:y1, x0:x1]*(1-a_) + v_*a_
    inbright[y0:y1, x0:x1] = np.maximum(inbright[y0:y1, x0:x1], a_)

new = col*(lo/luma(col))
mx = new.max(0)
t = np.where(mx > 1, np.clip((1-lo)/np.maximum(mx-lo, 1e-6), 0, 1), 1.0)   # too bright for the color: toward white
new = lo + (new - lo)*t
blend = np.clip((lo - 0.010)/0.020, 0, 1)*((wsum > 0.05) | (inbright > 0))
blend = np.maximum(blend, inbright*(lo > 0.002))     # whole glare of the bright stars
out = np.clip(old + (new - old)*blend, 0, 1).astype(np.float32)
buf = io.BytesIO(); fits.PrimaryHDU(out, fits.getheader('proc/stars.fit')).writeto(buf)
open(args.out, 'wb').write(buf.getvalue())
print('stars', n, ' bright stars from catalog', len(bright), ' pixels recolored %.1f%%' % (100*(blend > 0).mean()))
green = (blend > 0.99) & (out[1] > np.maximum(out[0], out[2]) + 0.01)
print('recolored star pixels where green is strongest: %d' % green.sum())

# check against the Gaia colors
ra, dec, g, bprp = np.loadtxt('spcc/gaia_colors.csv', delimiter=',', skiprows=1, unpack=True)
x, y = WCS(fits.getheader('spcc/uv_wcs.fit'), naxis=2).all_world2pix(ra, dec, 0)
H, W = lo.shape
yy, xx = np.mgrid[-4:5, -4:5]; apm = np.hypot(xx, yy) <= 4.5
def measure(layer):
    out_ = []
    for xi, yi, c in zip(x, y, bprp):
        ix, iy = int(round(xi)), int(round(yi))
        if not (4 <= ix < W-4 and 4 <= iy < H-4): continue
        f = layer[:, iy-4:iy+5, ix-4:ix+5][:, apm].sum(1)
        if f[1] > 0.5: out_.append((c, f[0]/f[1], f[2]/f[1]))
    return np.array(out_)
for nm, lay in [('current', old), ('calibrated', out)]:
    m = measure(lay)
    print(nm, ' n=%d  correlation with catalog color: R/G %.2f  B/G %.2f' % (len(m), np.corrcoef(m[:, 0], m[:, 1])[0, 1], np.corrcoef(m[:, 0], m[:, 2])[0, 1]))
    for label, a_, b_ in [('blue-white', -0.3, 0.3), ('Sun-like', 0.72, 0.92), ('orange', 1.5, 2.5)]:
        s = m[(m[:, 0] > a_) & (m[:, 0] < b_)]
        print('   %-10s n=%3d R/G %.3f B/G %.3f' % (label, len(s), np.median(s[:, 1]), np.median(s[:, 2])))
d = luma(out) - lo
print('star layer brightness change: max per pixel %.2e, total %.5f%%' % (np.abs(d).max(), 100*d.sum()/lo.sum()))
