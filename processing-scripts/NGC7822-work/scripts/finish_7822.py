#!/usr/bin/env python3
"""NGC 6960 (Western Veil), Canon T7 + Antlia Triband RGB Ultra: broadband natural-color finish, four variations.
No Ha/SII/OIII separation: the three camera channels are color-calibrated and stretched together (color-preserving).
usage: finish_veil.py <starless fits (camera space, pedestal 0.002)> <outdir> [--preview F] [--only A,B] [--tag _x] [--crop x0 y0 w h] [--set k=10 ...]
Stars are screened back from the real star layer (comb - starless_raw), never rebuilt from a finished picture.
"""
import os, sys, argparse, numpy as np, cv2
from astropy.io import fits
cv2.setNumThreads(4)
W0 = os.path.expanduser('~/NGC7822-work')
ap = argparse.ArgumentParser()
ap.add_argument('starless'); ap.add_argument('outdir'); ap.add_argument('--indir', required=True)
ap.add_argument('--preview', type=int, default=1); ap.add_argument('--only', default='A,B,C,D'); ap.add_argument('--tag', default='')
ap.add_argument('--crop', type=int, nargs=4)          # x0 y0 w h in output (top-down) pixels, full resolution
ap.add_argument('--lift', action='store_true'); ap.add_argument('--mid', action='store_true'); ap.add_argument('--combo', action='store_true'); ap.add_argument('--four', action='store_true'); ap.add_argument('--final', action='store_true'); ap.add_argument('--jpg', action='store_true'); ap.add_argument('--set', nargs='*', default=[])
a = ap.parse_args()
OVR = dict(kv.split('=') for kv in a.set)
F = a.preview; S = 1.0 / F
PED, CLIP, CAP = 0.002, 0.20, 0.985
M_ = 24   # trim the stack edges                   # array rows/cols = your framing (top aligned with NGC 6960 Recomposed.tif)

cal = np.load(W0 + '/scripts/cal.npz'); mul = cal['mul'].astype(np.float32); Mx = cal['M'].astype(np.float32)
T = np.load(W0 + '/scripts/cal2.npz')['T'].astype(np.float32).copy()
T[0] /= 0.986; T[2] /= 0.995                           # G2V stars neutral (from the Gaia fit)
Lclip = CLIP * float(T.sum(1).min())                   # common clip level: saturated cores stay white

def load(p, box=True):
    d = fits.getdata(p).astype(np.float32) - PED
    d = np.ascontiguousarray(d[:, M_:-M_, M_:-M_])
    if F > 1: d = np.stack([cv2.resize(c, None, fx=S, fy=S, interpolation=cv2.INTER_AREA) for c in d])
    return d
comb, sl_raw, sl = load(a.indir + '/comb_ped.fit'), load(a.indir + '/starless_comb_ped.fit'), load(a.starless)
stars_cam = comb - sl_raw; del comb, sl_raw      # kept signed: clipping before the matrix would bias faint stars to red
H, W = sl.shape[1:]
lum = lambda x: (0.2126 * x[0] + 0.7152 * x[1] + 0.0722 * x[2]).astype(np.float32)
gb = lambda x, s: cv2.GaussianBlur(x, (0, 0), max(s, 0.3))
smooth01 = lambda x: (lambda t: t * t * (3 - 2 * t))(np.clip(x, 0, 1))
def mat(M_, x): return np.einsum('ij,jyx->iyx', M_, x).astype(np.float32)

slw0 = sl * mul[:, None, None]                         # white-balanced camera space (G2V stars neutral)
Is0 = gb(slw0.mean(0), 8 * S)
# sky zero points: 'dark' = darkest 0.3-1.5% of the frame (keeps the faint diffuse hydrogen haze),
#                  'p35'  = 35th percentile of each smoothed channel (neutral sky, haze removed)
lo, hi = np.percentile(Is0[::4, ::4], [0.3, 1.5]); mk = (Is0 >= lo) & (Is0 <= hi)
SKY = {'dark': np.array([np.median(c[mk]) for c in slw0], np.float32),
       'p35': np.array([np.percentile(gb(c, 6 * S)[::4, ::4], 35) for c in slw0], np.float32)}
SKY['mid'] = 0.5 * (SKY['dark'] + SKY['p35'])                      # halfway between the two sky zeros
print('sky zero  dark', SKY['dark'].round(7), ' p35', SKY['p35'].round(7))
del Is0

def gamut_cap(x, cap=CAP):
    """Desaturate toward the pixel's own luminance just enough that no channel exceeds cap (no maxed-out color)."""
    Yx = lum(x); mx = x.max(0)
    s = np.where(mx > cap, np.clip((cap - Yx) / np.maximum(mx - Yx, 1e-6), 0, 1), 1.0)
    return np.minimum(s[None] * x + (1 - s[None]) * Yx[None], cap + 0.004)
def rolloff(o, knee=0.82):
    mx = o.max(0); new = np.where(mx > knee, knee + (CAP - knee) * np.tanh((mx - knee) / (CAP - knee)), mx)
    return o * (new / np.maximum(mx, 1e-6))[None]

def nebula(k, white, sat, gfl, bfl, bpf, cs, ls, detail, cfaint, mixa, skymode, tfl=0.0, refv=None, oacc=0.0, o0=0.10, o1=0.30, knee=0.82):
    slw = slw0 - SKY[skymode][:, None, None]
    Mm = (1 - mixa) * np.eye(3, dtype=np.float32) + mixa * Mx          # 0 = white balance only, 1 = full camera color matrix
    y = mat(Mm, slw)
    Rs = gb(np.clip(y[0], 0, None), 2 * S)
    y[1] = np.maximum(y[1], gfl * Rs); y[2] = np.maximum(y[2], bfl * Rs)  # pure red softens toward pink, as natural color shows
    if oacc:                                                           # oxygen/H-beta accent from the camera's own blue+green channels (filter passes them with [OIII])
        Rw = gb(np.clip(slw[0], 0, None), 8 * S); GBw = gb(0.5 * (slw[1] + slw[2]), 8 * S)
        e = smooth01((GBw / np.maximum(Rw, 1e-7) - o0) / (o1 - o0))                    # excess of blue+green over the hydrogen red, smoothed so it cannot color noise
        REF0 = refv if refv else 5e-4
        ee = oacc * e * smooth01((Rw - 0.08 * REF0) / (0.23 * REF0))                  # only where there is real signal
        Ry = gb(np.clip(y[0], 0, None), 4 * S)
        y[1] = y[1] + 0.35 * ee * Ry; y[2] = y[2] + 0.55 * ee * Ry; y[0] = y[0] * (1 - 0.70 * ee)
    if tfl:                                                            # oxygen-dominated gas looks teal, not pure green: blue follows green
        gdom = smooth01((gb(y[1], 2 * S) - gb(y[0], 2 * S)) / np.maximum(gb(y[1], 2 * S), 1e-6) * 4 + 0.5)
        y[2] = np.maximum(y[2], tfl * gdom * np.clip(y[1], 0, None))
    I = y.mean(0)
    I3 = gb(I, 3 * S)
    sigd = 1.4826 * np.median(np.abs((I - I3)[::2, ::2] - np.median((I - I3)[::2, ::2])))
    REF = float(np.percentile(I3[::3, ::3], 99.9))
    if refv: REF = refv                                              # fixed stretch scale, so a color change does not move the brightness of everything else
    w_hi = np.clip((I3 - 3 * sigd) / (20 * sigd), 0, 1)                  # smooth the luminance where there is little signal
    If = w_hi * gb(I, 0.8 * S) + (1 - w_hi) * gb(I, ls * S)
    xx = If - bpf * sigd                                              # soft toe at the black point: no hard-edged black cut-outs
    t = 0.5 * (xx + np.sqrt(xx * xx + sigd * sigd)) / (REF * white)
    L = np.arcsinh(k * t) / np.arcsinh(k)
    if detail: L = L + detail * (L - gb(L, 25 * S)) * smooth01((L - 0.12) / 0.2)
    L = np.clip(L, 0, None)
    ys = np.stack([gb(c, cs * S) for c in y]); Iv = np.maximum(ys.mean(0), 1e-6)
    w = smooth01((Iv - cfaint[0] * sigd) / (cfaint[1] * sigd))            # calmer color where there is little light
    out = np.empty_like(y)
    for c in range(3):
        r = np.clip(ys[c] / Iv, 0.05, 3.0)
        out[c] = L * (1 + (np.power(r, sat / 2.2) - 1) * w)
    return rolloff(np.clip(out, 0, None), knee), sigd, REF

stars_lin = np.minimum(mat(T, stars_cam), Lclip)
NSTAR = 1.1e-4 / F                                     # single-pixel noise level of the star layer (luminance units)
def starlayer(sk, strength, er, sat, halo=0.0):
    st = stars_lin
    if er > 0:
        kk = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
        e = np.stack([gb(cv2.erode(c, kk, iterations=er), 0.8) for c in st]); st = 0.45 * st + 0.55 * np.minimum(st, e)
    Ys = lum(st)
    wc = smooth01((Ys - 3 * NSTAR) / (20 * NSTAR))                         # faint stars: colors are noise, so they fade to neutral
    col = np.clip(st / np.where(np.abs(Ys) < 1e-7, 1e-7, Ys)[None], 0, 3)
    col = 1 + (col - 1) * wc[None]
    Yst = np.arcsinh(sk * np.clip(Ys / Lclip, 0, 1)) / np.arcsinh(sk)
    st_s = col * Yst[None]
    if halo:                                                            # bright-star wings only: pull the color toward neutral
        Yb = gb(Ys, 5 * S); wb = smooth01((Yb / Lclip - 0.004) / 0.02)
        hs = (1 - halo * wb)[None]
        Yl = lum(st_s)[None]; st_s = Yl + hs * (st_s - Yl)
    if sat != 1.0: st_s = lum(st_s)[None] + sat * (st_s - lum(st_s)[None])
    return gamut_cap(np.nan_to_num(np.clip(st_s, 0, None))) * strength

NB = dict(k=12, white=2.2, sat=1.15, gfl=0.10, bfl=0.10, bpf=1.5, cs=6, ls=1.5, detail=0.2, cfaint=(0.5, 4), mixa=0.6, skymode='p35', tfl=0.6)
V = {
 'A': (dict(NB), dict(sk=500, strength=1.0, er=0, sat=1.0), 0.05, 'natural color: color-preserving stretch, faithful emission colors, stars as recorded'),
 'B': (dict(NB, k=28, bpf=0.8, skymode='p35', ls=3, cs=6), dict(sk=500, strength=1.0, er=0, sat=1.0), 0.04, 'deeper stretch: fainter gas, keeps the diffuse red haze'),
 'C': (dict(NB, k=14, detail=0.3), dict(sk=150, strength=0.80, er=2, sat=1.0), 0.05, 'quieter stars: stars reduced so the filaments stand out'),
 'D': (dict(NB, k=12, sat=1.45, mixa=1.0), dict(sk=500, strength=1.0, er=0, sat=1.15), 0.05, 'richer color: more saturation, full camera color matrix'),
}
NA = V['A'][0]                                             # A's nebula, unchanged
V2 = {
 'A': (dict(NA), dict(sk=500, strength=1.0, er=0, sat=1.15), 0.05, 'A nebula + D star color'),
 'B': (dict(NA), dict(sk=500, strength=1.0, er=0, sat=1.35), 0.05, 'A nebula + stronger star color'),
 'C': (dict(NA), dict(sk=500, strength=1.0, er=0, sat=1.15, halo=0.55), 0.05, 'A nebula + D star color, blue halos calmed'),
 'D': (dict(NA), dict(sk=500, strength=1.0, er=2, sat=1.25), 0.05, 'A nebula + D-style star color, smaller stars'),
}
V3 = {   # final: A nebula, background stars halfway between AD2 (stronger color, full stars) and AD4 (smaller stars)
 'F': (dict(NA, tfl=0.9, refv=4.65e-4), dict(mix=[dict(sk=500, strength=1.0, er=0, sat=1.35), dict(sk=500, strength=1.0, er=2, sat=1.25)]), 0.05, 'A nebula (teal greens: tfl 0.9, REF held at the green version) + stars halfway between AD2 and AD4'),
}

STARS_A = dict(mix=[dict(sk=500, strength=1.0, er=0, sat=1.35), dict(sk=500, strength=1.0, er=2, sat=1.25)])
NF = dict(NA, tfl=0.9, refv=5.17e-4, knee=0.82)                    # the delivered All Nights nebula (recipe F); REF held so brightness stays comparable
V4 = {   # four variations of the All Nights stack (user request 18 Dec 2026)
 'A': (dict(NF), STARS_A, 0.05, 'natural color, as delivered (All Nights)'),
 'B': (dict(NF, k=30, bpf=0.9, ls=3.5, knee=0.60), STARS_A, 0.05, 'deeper stretch: faint outer hydrogen haze and dust lanes brought up'),
 'C': (dict(NF, detail=0.30, k=14, knee=0.50), dict(mix=[dict(sk=250, strength=1.0, er=5, sat=1.25), dict(sk=250, strength=1.0, er=5, sat=1.25)]), 0.05, 'smaller, quieter stars, extra local contrast, and gentler highlights so the bright core keeps its structure'),
 'D': (dict(NF, oacc=1.0, sat=1.3), STARS_A, 0.05, 'oxygen accent: hydrogen red with teal where the blue/green channels (oxygen, H-beta) are relatively strong'),
}
NL = dict(NF, oacc=1.0, sat=1.3, knee=0.25)                        # John's chosen final (D with knee 0.25)
V5 = {   # four strengths of a lifted black point and stretch on D, with extra smoothing of the faint gas (18 Dec 2026)
 'A': (dict(NL, skymode='dark', bpf=1.0, k=14, ls=2.5), STARS_A, 0.05, 'lift 1: sky zero from the darkest sky (keeps the haze), slightly stronger stretch'),
 'B': (dict(NL, skymode='dark', bpf=0.5, k=18, ls=3.0, cs=8), STARS_A, 0.06, 'lift 2'),
 'C': (dict(NL, skymode='dark', bpf=0.0, k=24, ls=3.5, cs=10), STARS_A, 0.07, 'lift 3'),
 'D': (dict(NL, skymode='dark', bpf=-0.5, k=32, ls=4.0, cs=12), STARS_A, 0.08, 'lift 4'),
}
V6 = {   # one version halfway between the final (D, knee 0.25) and lift 1 (John, 18 Dec 2026)
 'M': (dict(NL, skymode='mid', bpf=1.25, k=13, ls=2.0), STARS_A, 0.05, 'halfway between the final and lift 1'),
}
if a.four: V = V4
if a.lift: V = V5
if a.mid: V = V6
if a.combo: V = V2
if a.final: V = V3
def conv(v, like):
    if isinstance(like, tuple): return tuple(float(x) for x in v.split(','))
    return float(v) if isinstance(like, (int, float)) else v
os.makedirs(a.outdir, exist_ok=True)
for name in [n for n in a.only.split(',') if n in V]:
    nk, sk, skyl, label = V[name]
    for kk_, vv in OVR.items():
        if kk_ in nk: nk[kk_] = conv(vv, nk[kk_])
        elif kk_ in sk: sk[kk_] = conv(vv, sk[kk_])
        elif kk_ == 'skyl': skyl = float(vv)
    n_s, sigd, REF = nebula(**nk)
    st_s = 0.5 * (starlayer(**sk['mix'][0]) + starlayer(**sk['mix'][1])) if 'mix' in sk else starlayer(**sk)
    out = 1 - (1 - np.clip(n_s, 0, 1)) * (1 - np.clip(st_s, 0, 1))
    out = out * (1 - skyl) + skyl
    out = gamut_cap(np.clip(out, 0, 1))
    if a.crop and F == 1:
        x0, y0, w_, h_ = a.crop; out = out[:, H - y0 - h_:H - y0, x0:x0 + w_]
    img = out[:, ::-1, :].transpose(1, 2, 0)[:, :, ::-1]                      # top-down, BGR
    rng = np.random.default_rng(1)
    img8 = np.clip(img * 255 + rng.random(img.shape[:2])[:, :, None], 0, 255).astype(np.uint8)
    path = '%s/NGC7822_%s%s.%s' % (a.outdir, name, a.tag, 'jpg' if a.jpg else 'png')
    cv2.imwrite(path, img8, [cv2.IMWRITE_JPEG_QUALITY, 92] if a.jpg else [])
    print(name, 'saved', path, img8.shape, '| noise %.2e REF %.2e' % (sigd, REF), '| sky median', np.median(out, axis=(1, 2)).round(3), '| max', out.max().round(3), flush=True)
