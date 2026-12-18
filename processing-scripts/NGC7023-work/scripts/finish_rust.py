#!/usr/bin/env python3
"""Reflection-nebula finish (NGC 7023), v2: linear camera-space starless + star layers -> four rust-dust variations (v2).
usage: finish.py <starless fits (camera space, pedestal 0.002)> <outdir> [--crop x0 y0 w h] [--only A,B] [--tag _x]
Stars are screened back from the real star layer (comb - starless), never rebuilt from a finished picture.
Faint areas: luminance and colour are smoothed in proportion to how little signal there is, so noise is not stretched.
"""
import os, argparse, numpy as np, cv2
from astropy.io import fits
W0 = os.path.expanduser('~/NGC7023-work')
ap = argparse.ArgumentParser()
ap.add_argument('starless'); ap.add_argument('outdir')
ap.add_argument('--crop', type=int, nargs=4)
ap.add_argument('--only', default='A,B,C,D')
ap.add_argument('--tag', default='_v2')
a = ap.parse_args()
PED, CLIP, CAP = 0.002, 0.20, 0.985
KAPPA, CHROMA_FULL, EDGE = 1.8, 4.0, 40
RUST = np.array([0.30, -0.04, -0.30], np.float32)   # chroma/Y of the chosen rust-brown dust hue (R,G,B)

cal = np.load(W0 + '/cal2.npz'); T = cal['T'].copy()
T[0] /= 1.054; T[2] /= 0.986                      # G2V stars neutral
L = CLIP * T.sum(1).min()                           # common clip level: saturated cores stay white

def load(p):
    d = fits.getdata(p).astype(np.float32) - PED
    if a.crop:
        x0, y0, w, h = a.crop; H = d.shape[1]
        d = d[:, H - y0 - h:H - y0, x0:x0 + w]
    return np.ascontiguousarray(d)
comb, sl_raw, sl = load(W0 + '/fin/comb_ped.fit'), load(W0 + '/fin/starless_comb_ped.fit'), load(a.starless)
stars_cam = np.clip(comb - sl_raw, 0, None)         # the real star layer (linear)
mat = lambda d: np.einsum('ij,jyx->iyx', T, d).astype(np.float32)
neb = mat(sl); stars = np.minimum(mat(stars_cam), L)
del comb, sl_raw, sl, stars_cam
lum = lambda x: (0.2126 * x[0] + 0.7152 * x[1] + 0.0722 * x[2]).astype(np.float32)
gb = lambda x, s: cv2.GaussianBlur(x, (0, 0), s)
def slow(x, s, f=4):                                 # big-sigma blur done at reduced size
    h, w = x.shape[-2:]
    r = lambda c: cv2.resize(gb(cv2.resize(c, (w // f, h // f), interpolation=cv2.INTER_AREA), s / f), (w, h), interpolation=cv2.INTER_LINEAR)
    return r(x) if x.ndim == 2 else np.stack([r(c) for c in x])
H, W = neb.shape[1:]
Y = lum(neb)
sigd = 1.4826 * np.median(np.abs((Y - gb(Y, 3))[::3, ::3]))
core = float(np.percentile(Y, 99.97))
print('luminance noise (px) %.2e  | p99 %.2e  p99.97 (core) %.2e' % (sigd, np.percentile(Y, 99), core))
Y3 = gb(Y, 3.0)                                      # signal level used to decide how much to smooth
asinh_st = lambda y, k: np.arcsinh(k * y) / np.arcsinh(k)

def gamut_cap(x, cap=CAP):
    """Desaturate toward the pixel's own luminance just enough that no channel exceeds cap (no maxed-out colour)."""
    Yx = lum(x); m = x.max(0)
    s = np.where(m > cap, np.clip((cap - Yx) / np.maximum(m - Yx, 1e-6), 0, 1), 1.0)
    out = s[None] * x + (1 - s[None]) * Yx[None]
    return np.minimum(out, cap + 0.004)

def prepare_rust(v):
    """Luminance: faint areas smoothed hard (continuous dust). Colour: the data's own mean dust colour, pulled in where
    the per-pixel colour is too noisy to trust; blue reflection patches keep their own colour."""
    ls, ls2, cs, alpha, boost = v['ls'], v['ls2'], v['cs'], v['alpha'], v['boost']
    w_hi = np.clip((Y3 - 4 * sigd) / (24 * sigd), 0, 1)         # bright core keeps its own detail
    w_vf = np.clip((Y3 - 1 * sigd) / (6 * sigd), 0, 1)
    # StarNet leaves small dark dips where stars were: close them (grey closing) before the faint-area smoothing
    Ycl = cv2.morphologyEx(gb(Y, 1.5), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (17, 17)))
    w_c = np.clip((Y3 - 20 * sigd) / (40 * sigd), 0, 1)            # only the bright core keeps raw pixels; the dust uses the dot-closed layer
    Yh = w_c * Y + (1 - w_c) * Ycl
    Yf = w_hi * Yh + (1 - w_hi) * (w_vf * gb(Ycl, ls) + (1 - w_vf) * slow(Ycl, ls2))
    C = neb - Y[None]
    Cslow = slow(C, cs)
    Cmid = np.stack([gb(c, 3.0) for c in C])
    wm = np.clip((Y3 - 6 * sigd) / (40 * sigd), 0, 1)[None]
    wf = np.clip((Y3 - 60 * sigd) / (200 * sigd), 0, 1)[None]
    Cf = (1 - wm) * Cslow + wm * ((1 - wf) * Cmid + wf * C)
    Ysky = float(np.median(Y[::7, ::7]))
    Yc = np.clip(slow(Y, 10.0) - Ysky, 0, None)                 # light above the sky: colour only where there is light
    dust = (Y3 > 6 * sigd) & (Y3 < 40 * sigd)
    rat = Cslow / np.maximum(Yc[None], 4e-6)                   # floor: tiny Yc in the sky must not read as 'blue patch'
    blue = np.clip((rat[2] - rat[0]) / 0.5, 0, 1)
    sel = dust & (blue < 0.2)
    cd = np.array([np.median(rat[c][sel]) for c in range(3)])
    cd = cd - lum(cd[:, None, None])[0, 0]                      # keep it pure chroma
    print('  dust chroma/Y (R,G,B) = %s from %d px' % (np.round(cd, 3), sel.sum()))
    print('  (data dust chroma is purple-ish: the triband filter blocks the dust continuum; hue below is chosen)')
    cd = RUST * boost
    pw = (alpha * (1 - blue) * (1 - wf[0]))[None]
    Cf = Cf + pw * (cd[:, None, None] * Yc[None] - Cf)
    # brighter reflection light (the blue patches and the halo of the Iris) goes toward a blue hue: in this filtered data
    # their own chroma comes out magenta; the bright core keeps its own measured colour
    BLUE = np.array([-0.15, -0.01, 0.56], np.float32)
    w_bl = (np.clip((Yc - 1.5e-5) / 3.5e-5, 0, 1) * (1 - np.clip((Yc - 1.2e-4) / 1.5e-4, 0, 1)) * 0.9)[None]
    Cf = (1 - w_bl) * Cf + w_bl * (BLUE[:, None, None] * Yc[None])
    Cf = np.clip(Cf, -KAPPA * Yc[None], KAPPA * Yc[None]) * np.clip(Yc / (0.3 * sigd), 0, 1)[None]
    return Yf[None] + v['sat'] * Cf, Yf, dust

def solve_k(x, target):
    lo, hi = 1.0, 20000.0
    for _ in range(60):
        mid = (lo * hi) ** 0.5
        if np.arcsinh(mid * x) / np.arcsinh(mid) < target: lo = mid
        else: hi = mid
    return (lo * hi) ** 0.5

def local_contrast(out, s, amount):
    Yo = lum(out); Yb = gb(Yo, s)
    gain = 1 + amount * np.clip(1 - Yb / 0.8, 0, 1)
    return out * (np.clip(Yb + (Yo - Yb) * gain, 0, None) / np.clip(Yo, 1e-6, None))[None]

def reduce_stars(st, iters):
    if iters <= 0: return st
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
    e = np.stack([gb(cv2.erode(c, k, iterations=iters), 0.8) for c in st])
    return 0.45 * st + 0.55 * np.minimum(st, e)

variants = {   # target: stretched brightness of typical dust; boost: rust-colour strength; alpha: how far faint colour is pulled to the mean dust colour
    'A': dict(target=0.20, white=2.0, sat=1.0, boost=1.4, alpha=0.92, ls=7.0, ls2=16.0, cs=60, lc=None, sk=400, ss=1.00, er=0, sky=0.03, bpf=0.0,
              label='rust dust, closest reading: continuous brown dust with dark lanes, blue core, stars as seen'),
    'B': dict(target=0.30, white=2.0, sat=1.0, boost=1.4, alpha=0.92, ls=10.0, ls2=18.0, cs=60, lc=None, sk=400, ss=1.00, er=0, sky=0.03, bpf=0.0,
              label='brighter dust: same colour, dust lifted to mid-tones'),
    'C': dict(target=0.24, white=2.0, sat=1.0, boost=2.1, alpha=0.95, ls=7.0, ls2=16.0, cs=60, lc=None, sk=400, ss=1.00, er=0, sky=0.03, bpf=0.0,
              label='warmer rust: dust colour pushed toward orange-brown'),
    'D': dict(target=0.22, white=2.0, sat=1.0, boost=1.4, alpha=0.92, ls=7.0, ls2=16.0, cs=60, lc=(70, 0.7), sk=400, ss=1.00, er=1, sky=0.025, bpf=0.0,
              label='dark-lane contrast: dust structure and dark nebulae pushed apart, smaller stars'),
}
os.makedirs(a.outdir, exist_ok=True)
for name in a.only.split(','):
    v = variants[name]
    x2, Yf, dust = prepare_rust(v)
    bp = (np.median(x2, axis=(1, 2)) + v['bpf'] * sigd)[:, None, None]
    dm = (Y3 > 2 * sigd) & (Y3 < 10 * sigd)                      # the faint extended dust
    Yd = float(np.median(Yf[dm])) - float(np.median(Yf))
    k = solve_k(Yd / (core * v['white']), v['target'])
    print(name, 'dust level %.2e  -> asinh k = %.0f' % (Yd, k))
    xr = x2 - bp
    Ypos_raw = lum(xr)
    sf = 0.35 * Yd                                              # soft toe: dust fades out instead of ending at a hard edge
    Ypos = sf * np.logaddexp(0, Ypos_raw / sf)
    Ystr = asinh_st(Ypos / (core * v['white']), k)
    ratio = np.clip(1 + (x2 - lum(x2)[None]) / np.maximum(Ypos, 1e-9)[None], 0.2, 3.0)   # chroma from the data, not from the per-channel black point (that made the sky navy)
    n_ratio = Ystr[None] * ratio                                 # colour-preserving stretch: same hue at every brightness
    n_core = asinh_st(np.clip(xr / (core * 1.3), 0, None), 35)   # bright core: per-channel, gentle, keeps detail and white
    # reflection light is blue, but the triband filter leaves the green low so it measures magenta: take the red that
    # is in excess of green out of the bright patches (self-limiting: it does nothing where G already >= min(R,B))
    exc = gb(np.clip(np.minimum(n_core[0], n_core[2]) - n_core[1], 0, None), 2.0)
    n_core = n_core.copy(); n_core[0] = n_core[0] - 0.85 * exc
    n_core = np.clip(n_core, 0, None)
    wb = np.clip((Y3 - 0.8 * sigd) / (2.7 * sigd), 0, 1)[None]
    n_s = gamut_cap((1 - wb) * n_ratio + wb * n_core)
    # bluish reflection light measures violet/magenta through the triband filter: move it to a natural blue (B > G >= R).
    # Only where blue already beats red, so the brown dust and the white core are untouched.
    Rr, Gg, Bb = n_s
    s_bl = gb(np.clip(((Bb - Rr) / np.maximum(Bb, 1e-3) - 0.05) / 0.15, 0, 1) * np.clip(Bb / 0.06, 0, 1), 2.0)[None]
    tgt = np.stack([np.minimum(Rr, 1.1 * Gg), np.maximum(Gg, 0.55 * Bb), Bb])
    n_s = (1 - s_bl) * n_s + s_bl * tgt
    if v['lc']: n_s = local_contrast(n_s, *v['lc'])
    st = reduce_stars(stars, v['er'])
    Ys = lum(st)
    st_s = st / np.clip(Ys, 1e-7, None)[None] * asinh_st(np.clip(Ys / L, 0, 1), v['sk'])[None]
    st_s = gamut_cap(np.nan_to_num(st_s))
    out = 1 - (1 - n_s) * (1 - np.clip(st_s, 0, 1) * v['ss'])
    out = out * (1 - v['sky']) + v['sky']
    out = gamut_cap(np.clip(out, 0, 1))
    if not a.crop: out = out[:, EDGE:-EDGE, EDGE:-EDGE]
    img = (out[:, ::-1, :].transpose(1, 2, 0)[:, :, ::-1] * 255 + 0.5).astype(np.uint8)
    path = '%s/NGC7023_%s%s.png' % (a.outdir, name, a.tag)
    cv2.imwrite(path, img)
    print(name, 'saved', path, '|', v['label'], '| sky median', np.median(out, axis=(1, 2)).round(3), '| max', out.max().round(3))
