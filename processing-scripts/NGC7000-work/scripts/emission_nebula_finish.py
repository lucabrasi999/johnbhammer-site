#!/usr/bin/env python3
"""Emission nebula finish: separated reds, greens and blues (the user's default).

Default "separated" method (Veil_SII_green_31_final), set 2026-12-12: Ha+SII red,
OIII teal/blue, green added where SII is strong compared with Ha. Every color is
adjustable per nebula. --palette strict gives Ha red, SII green, OIII blue.
Full notes: project doc claude/emission-nebula-processing.md

Inputs are LINEAR, aligned, cropped, background-removed, STARLESS, denoised bands
(float 0-1 FITS), plus an optional already-stretched star layer (RGB FITS).
This writes a Siril 1.4 script; run that script with siril-cli.
Needs numpy, scipy and astropy. Keep the work folder path free of spaces.

Example:
  python3 emission_nebula_finish.py --root ~/mnt/Veil-work \
      --siril-root /Users/USER/Veil-work \
      --ha gx/Ha_dn.fits --sii gx/SII_dn.fits --oiii gx/OIII_all_dn.fits \
      --stars proc/stars.fit --name Veil
"""
import argparse
import os
import sys

import numpy as np
from astropy.io import fits
from scipy.ndimage import gaussian_filter

GAIN = {'Ha': 0.27, 'SII': 0.25, 'OIII': 0.27}   # sky-to-99.5th-percentile span
PEDESTAL = 0.04
SHADOW = 0.012
STAR_STRENGTH = 0.75
GLOW_BLUR = 8                                    # pixels
GLOW_PERCENTILES = (3, 97)                       # of the blurred linear Ha
ACCENT_GREEN_FULL = 0.55     # green added at --sii-accent 1
ACCENT_RED_CUT = 0.6         # how far red is pulled back inside accent patches

p = argparse.ArgumentParser(description=__doc__.split('\n')[0])
p.add_argument('--root', required=True, help='work folder as this Python sees it')
p.add_argument('--siril-root', help='same folder as Siril sees it (default: --root)')
p.add_argument('--ha', required=True, help='linear starless Ha, relative to root')
p.add_argument('--sii', help='linear starless SII; without it green stays empty (untested)')
p.add_argument('--oiii', required=True, help='linear starless OIII')
p.add_argument('--stars', help='stretched RGB star layer')
p.add_argument('--name', required=True, help='used in the output file names')
# color settings
p.add_argument('--palette', choices=['separated', 'strict'], default='separated',
               help='separated: Ha+SII red, OIII teal/blue, SII accent green (default); '
                    'strict: Ha red, SII green, OIII blue (reads gold where Ha and SII overlap)')
p.add_argument('--red', type=float, default=1.0, help='strength of red (Ha)')
p.add_argument('--green', type=float, default=1.0, help='strength of green (SII)')
p.add_argument('--blue', type=float, default=1.0, help='strength of blue (OIII)')
p.add_argument('--sii-accent', type=float,
               help='green where SII is strong compared with Ha; 0 to 1. '
                    'Default 0.3125 for separated, 0 for strict or without SII')
p.add_argument('--accent-threshold', type=float, default=0.492,
               help='0.5 + (stretched SII - Ha) at which the accent starts; raise it '
                    'when the nebula fills the frame, so only unusual SII turns green')
p.add_argument('--accent-softness', type=float, default=0.035,
               help='width of the accent ramp; larger = softer patch edges')
p.add_argument('--scnr', type=float, default=0.0,
               help='Siril green removal (rmgreen, average neutral) on the starless '
                    'picture, 0 to 1; 0 = off')
p.add_argument('--saturation', type=float, default=1.3,
               help='color saturation on the nebula')
p.add_argument('--glow', type=float, default=0.20,
               help='strength of the faint red Ha clouds; 0 = off')
p.add_argument('--midtones', type=float, default=0.14,
               help='stretch midtones; higher = less stretch (0.17 = softer)')
for b in GAIN:
    p.add_argument(f'--sky-{b.lower()}', type=float,
                   help=f'linear sky level of {b}; default is the frame median')
p.add_argument('--no-mirror', action='store_true',
               help='do not mirrorx the result (check orientation against the sky)')
a = p.parse_args()
if a.sii_accent is None:
    a.sii_accent = 0.3125 if (a.palette == 'separated' and a.sii) else 0.0

if min(a.red, a.green, a.blue) < 0:
    sys.exit('--red, --green and --blue cannot be negative')
if not 0 <= a.sii_accent <= 1:
    sys.exit('--sii-accent must be between 0 and 1')
if not a.sii and a.sii_accent:
    sys.exit('--sii-accent needs --sii')

root = os.path.abspath(os.path.expanduser(a.root))
sroot = (a.siril_root or root).rstrip('/')
if ' ' in sroot:
    sys.exit('The work folder path must not contain spaces.')
tmp = f'finish_{a.name}'
os.makedirs(f'{root}/{tmp}', exist_ok=True)
os.makedirs(f'{root}/results', exist_ok=True)


def load(rel):
    d = fits.getdata(f'{root}/{rel}').astype(float)
    if d.max() > 2:
        sys.exit(f'{rel}: expected float data on a 0-1 scale, max is {d.max():.0f}')
    return d


bands = {'Ha': a.ha, 'SII': a.sii or a.ha, 'OIII': a.oiii}
lines = ['requires 1.4.0', 'set32bits', 'setext fit', f'cd {sroot}/{tmp}']

for band, rel in bands.items():
    d = load(rel)
    gain = GAIN['Ha'] if (band == 'SII' and not a.sii) else GAIN[band]
    given = getattr(a, f'sky_{band.lower()}')
    sky = np.median(d) if given is None else given
    top = np.percentile(d, 99.5)
    k = gain / (top - sky)
    print(f'{band}: sky {sky:.7f}  p99.5 {top:.7f}  scale {k:.3f}')
    lines += [f'load {sroot}/{rel}', f'save in_{band}',
              f'pm "min(max(($in_{band}$ - {sky:.7f}) * {k:.3f} + {PEDESTAL}, 0), 1)"',
              f'mtf {SHADOW} {a.midtones:g} 1', f'save n{band}']

lo, hi = np.percentile(gaussian_filter(load(a.ha), GLOW_BLUR), GLOW_PERCENTILES)
print(f'glow: from {lo:.7f} to {hi:.7f}')
lines += [f'load {sroot}/{a.ha}', f'gauss {GLOW_BLUR}', 'save glow_lin',
          f'pm "min(max(($glow_lin$ - {lo:.7f}) / {hi - lo:.7f}, 0), 1) ^ 0.75"',
          'save glow']

# Optional green where SII is strong compared with Ha.
red_cut = green_add = ''
if a.sii_accent > 0:
    lines += ['pm "0.5 + $nSII$ - $nHa$"', 'save d_raw', 'load d_raw', 'gauss 4', 'save d_s',
              f'pm "min(max(($d_s$ - {a.accent_threshold:g}) / {a.accent_softness:g}, 0), 1)'
              ' * min(max((max($nHa$, $nSII$) - 0.22) / 0.1, 0), 1)"', 'save wS']
    cut = ACCENT_RED_CUT * min(1.0, a.sii_accent / 0.25)   # eases in from zero
    red_cut = f' * (1 - {cut:g} * $wS$)'
    green_add = f' + {ACCENT_GREEN_FULL * a.sii_accent:g} * $wS$ * $nSII$'

# Color mapping.
if a.palette == 'strict':
    red = f'$nHa${red_cut}'
    green = f'min($nSII${green_add}, 1)' if a.sii else '0 * $nHa$'
    blue = '$nOIII$'
else:   # separated: the user's default
    red = ('max(0.6 * $nHa$ + 0.4 * $nSII$ - 0.3 * max($nOIII$ - $nHa$, 0), 0)'
           f'{red_cut}')
    green = ('min(0.78 * $nOIII$ - 0.3 * max($nOIII$ - max($nHa$, 0.5), 0) + 0.16 * $nHa$'
             f' + 0.25 * max($nHa$ - $nSII$, 0){green_add}, 1)')
    blue = 'min(0.95 * $nOIII$ ^ 1.3 + 0.08 * $nHa$ + 0.02 * $nSII$, 1)'

for c, expr, strength in (('R', red, a.red), ('G', green, a.green), ('B', blue, a.blue)):
    if strength != 1:
        expr = f'min({strength:g} * ({expr}), 1)'
    lines += [f'pm "{expr}"', f'save w{c}0']

lines += [
    # color weight: 0 on empty sky (kept neutral), 1 on the nebula
    'pm "min(max((max($nHa$, max($nSII$, $nOIII$)) - 0.18) / 0.2, 0), 1)"', 'save wW',
    'pm "($nHa$ + $nSII$ + $nOIII$) / 3"', 'save wN',
    'pm "($wR0$ + $wG0$ + $wB0$) / 3"', 'save wL',
]
for c in 'RGB':   # saturation on the nebula
    lines += [f'pm "min(max($wN$ + $wW$ * ($wL$ + {a.saturation:g} * ($w{c}0$ - $wL$)'
              ' - $wN$), 0), 1)"', f'save w{c}1']
lines += [   # red Ha glow (green and blue eased down with it)
    f'pm "$wR1$ + {a.glow:g} * $glow$ * (1 - $wR1$)"', 'save wR',
    f'pm "max($wG1$ - {0.15 * a.glow:g} * $glow$, 0)"', 'save wG',
    f'pm "max($wB1$ - {0.02 * a.glow:g} * $glow$, 0)"', 'save wB',
    'rgbcomp wR wG wB -out=w_starless',
]
if a.scnr > 0:   # before the stars go on, so they keep their own color
    lines += ['load w_starless', f'rmgreen 0 {a.scnr:g}', 'save w_starless',
              'split wR wG wB']

if a.stars:
    lines += [f'load {sroot}/{a.stars}', 'split stR stG stB']
    for c in 'RGB':
        lines += [f'pm "1 - (1 - $w{c}$) * (1 - {STAR_STRENGTH} * $st{c}$)"', f'save wf{c}']
    lines += ['rgbcomp wfR wfG wfB -out=w_final']
    outputs = [('w_final', f'{a.name}_final'), ('w_starless', f'{a.name}_starless')]
else:
    outputs = [('w_starless', f'{a.name}_starless')]

for src, out in outputs:
    lines += [f'load {src}'] + ([] if a.no_mirror else ['mirrorx'])
    dest = f'{sroot}/results/{out}'
    lines += [f'save {dest}', f'savetif {dest}', f'savejpg {dest} 95', f'savepng {dest}']
lines += ['close']

script = f'{root}/{tmp}/{a.name}_finish.ssf'
with open(script, 'w') as fh:
    fh.write('\n'.join(lines) + '\n')
print('wrote', script)
print(f'run:  siril-cli -d {sroot} -s {sroot}/{tmp}/{a.name}_finish.ssf')
