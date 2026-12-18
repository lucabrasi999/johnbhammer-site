#!/usr/bin/env python3
"""Reflection-nebula finish (NGC 7023), v2: linear camera-space starless + star layers -> four variations.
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
ap.add_argument('--tag', default='')
a = ap.parse_args()
PED, CLIP, CAP = 0.002, 0.20, 0.985
KAPPA, CHROMA_FULL, EDGE = 1.8, 4.0, 40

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

def prepare_nebula(sat, lum_smooth, chroma_slow):
    """Luminance: denoised in faint areas. Colour: smooth where faint, fine where bright."""
    w_hi = np.clip((Y3 - 4 * sigd) / (24 * sigd), 0, 1)
    Yf = w_hi * Y + (1 - w_hi) * gb(Y, lum_smooth)
    C = neb - Y[None]
    Cslow = slow(C, chroma_slow)
    Cmid = np.stack([gb(c, 3.0) for c in C])
    wm = np.clip((Y3 - 6 * sigd) / (40 * sigd), 0, 1)[None]
    wf = np.clip((Y3 - 60 * sigd) / (200 * sigd), 0, 1)[None]
    Cf = (1 - wm) * Cslow + wm * ((1 - wf) * Cmid + wf * C)
    # colour must come with light: where the smoothed luminance is faint, shrink colour toward neutral,
    # so zero-luminance colour residuals (tiny leftover gradients) cannot show up as coloured patches
    Yc = np.clip(slow(Y, max(lum_smooth, 6.0)), 0, None)
    Cf = np.clip(Cf, -KAPPA * Yc[None], KAPPA * Yc[None]) * np.clip(Yc / (CHROMA_FULL * sigd), 0, 1)[None]
    return Yf[None] + sat * Cf, Yf

def local_contrast(out, s, amount):
    Yo = lum(out); Yb = gb(Yo, s)
    gain = 1 + amount * np.clip(1 - Yb / 0.8, 0, 1)
    return out * (np.clip(Yb + (Yo - Yb) * gain, 0, None) / np.clip(Yo, 1e-6, None))[None]

def reduce_stars(st, iters):
    if iters <= 0: return st
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
    e = np.stack([gb(cv2.erode(c, k, iterations=iters), 0.8) for c in st])
    return 0.45 * st + 0.55 * np.minimum(st, e)

variants = {   # k: asinh strength; white: x core; sat: colour; ls: faint-luminance smoothing px; cs: faint-colour smoothing px; sk: star stretch
    'A': dict(k=35, white=1.3, sat=1.0, ls=4.0, cs=20, lc=None, sk=500, ss=1.00, er=0, sky=0.055, bpf=0.5,
              label='natural balance: moderate stretch, dust visible but quiet, stars as seen'),
    'B': dict(k=60, white=1.3, sat=1.1, ls=6.0, cs=45, lc=None, sk=400, ss=0.90, er=0, sky=0.07, bpf=0.3,
              label='deep dust: strong stretch of the faint dust, smoothed hard to keep noise out, stars slightly softer'),
    'C': dict(k=12, white=0.9, sat=1.0, ls=3.5, cs=20, lc=(16, 0.8), sk=500, ss=1.00, er=0, sky=0.040, bpf=1.5,
              label='core detail: darker background, extra local contrast in the bright filaments'),
    'D': dict(k=35, white=1.3, sat=1.6, ls=4.0, cs=20, lc=None, sk=500, ss=0.90, er=1, sky=0.055, bpf=0.5,
              label='richer color with smaller stars'),
}
os.makedirs(a.outdir, exist_ok=True)
for name in a.only.split(','):
    v = variants[name]
    x2, Yf = prepare_nebula(v['sat'], v['ls'], v['cs'])
    bp = (np.median(x2, axis=(1, 2)) + v['bpf'] * sigd)[:, None, None]
    n_s = asinh_st(np.clip((x2 - bp) / (core * v['white']), 0, None), v['k'])
    n_s = gamut_cap(n_s)
    if v['lc']: n_s = local_contrast(n_s, *v['lc'])
    st = reduce_stars(stars, v['er'])
    Ys = lum(st)
    st_s = st / np.clip(Ys, 1e-7, None)[None] * asinh_st(np.clip(Ys / L, 0, 1), v['sk'])[None]
    st_s = gamut_cap(np.nan_to_num(st_s))                       # saturated cores go white, colour is not clipped
    out = 1 - (1 - n_s) * (1 - np.clip(st_s, 0, 1) * v['ss'])
    out = out * (1 - v['sky']) + v['sky']
    out = gamut_cap(np.clip(out, 0, 1))
    if not a.crop: out = out[:, EDGE:-EDGE, EDGE:-EDGE]       # drop the stack's edge band
    img = (out[:, ::-1, :].transpose(1, 2, 0)[:, :, ::-1] * 255 + 0.5).astype(np.uint8)
    path = '%s/NGC7023_%s%s.png' % (a.outdir, name, a.tag)
    cv2.imwrite(path, img)
    print(name, 'saved', path, '|', v['label'], '| sky median', np.median(out, axis=(1, 2)).round(3), '| max', out.max().round(3))
