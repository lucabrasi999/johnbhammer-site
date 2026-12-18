#!/usr/bin/env python3
"""Write a sky position solution (WCS) into a copy of the linear UV/IR picture, from Gaia DR3 star
positions in spcc/gaia_field.csv. Used because Siril's online plate-solving catalog was down.
The star lists come from the ESA Gaia archive (gea.esac.esa.int/tap-server/tap/sync, table
gaiadr3.gaia_source_lite, circle around the field): gaia_field.csv = ra, dec, phot_g_mean_mag, G<11;
gaia_colors.csv (for scripts 24 and 25) = the same plus bp_rp."""
import numpy as np, io, sys
from scipy import ndimage
from astropy.io import fits
from astropy.coordinates import SkyCoord
import astropy.units as u
from astropy.wcs.utils import fit_wcs_from_points

hdu = fits.open('proc/uv_gx.fit')[0]
data, hdr = hdu.data.astype(np.float64), hdu.header.copy()
img = data.mean(0)
H, W = img.shape
hp = img - ndimage.median_filter(img, 15)
sm = ndimage.gaussian_filter(hp, 1.0)
noise = 1.4826*np.median(np.abs(sm - np.median(sm)))
peaks = (sm == ndimage.maximum_filter(sm, 9)) & (sm > 12*noise)
yy, xx = np.nonzero(peaks)
stars = []
for y, x in zip(yy, xx):
    if y < 5 or x < 5 or y >= H-5 or x >= W-5: continue
    c = np.clip(hp[y-3:y+4, x-3:x+4], 0, None); s = c.sum()
    gy, gx = np.mgrid[-3:4, -3:4]
    stars.append((x + (c*gx).sum()/s, y + (c*gy).sum()/s, s))
stars = np.array(stars); stars = stars[np.argsort(-stars[:, 2])]
print('image stars', len(stars))

ra, dec, g = np.loadtxt('spcc/gaia_field.csv', delimiter=',', skiprows=1, unpack=True)
ra0, dec0 = np.radians(314.106), np.radians(44.299)
r, d = np.radians(ra), np.radians(dec)
den = np.sin(dec0)*np.sin(d) + np.cos(dec0)*np.cos(d)*np.cos(r-ra0)
xi = np.cos(d)*np.sin(r-ra0)/den
eta = (np.cos(dec0)*np.sin(d) - np.sin(dec0)*np.cos(d)*np.cos(r-ra0))/den
scale = 3.76e-3/129.0                      # radians per pixel
cat = np.c_[xi, eta]/scale
cen = np.array([W/2, H/2])

best = (0,)
bi = stars[:120, :2] - cen
for par in (1, -1):
    bc = cat[:300]*[par, 1]
    for th in np.arange(0, 360, 0.5):
        t = np.radians(th); R = np.array([[np.cos(t), -np.sin(t)], [np.sin(t), np.cos(t)]])
        off = (bi[:, None, :] - (bc @ R.T)[None, :, :]).reshape(-1, 2)
        off = off[(np.abs(off) < 900).all(1)]
        hist, ex, ey = np.histogram2d(off[:, 0], off[:, 1], bins=180, range=[[-900, 900]]*2)
        k = hist.max()
        if k > best[0]:
            i, j = np.unravel_index(hist.argmax(), hist.shape)
            best = (k, par, th, R, np.array([(ex[i]+ex[i+1])/2, (ey[j]+ey[j+1])/2]))
k, par, th, R, t0 = best
print('coarse match: votes', int(k), 'parity', par, 'angle', th, 'offset', t0.round())

pred = (cat*[par, 1]) @ R.T + t0 + cen
from scipy.spatial import cKDTree
tree = cKDTree(stars[:, :2])
def design(p, order):
    q = (p - cen)/1500
    return np.stack([q[:, 0]**i * q[:, 1]**(n-i) for n in range(order+1) for i in range(n+1)], 1)
p = pred.copy()
for tol, order in [(20, 1), (12, 1), (8, 2), (5, 3), (3, 3), (2.5, 3)]:
    dist, idx = tree.query(p)
    inside = (p > 0).all(1) & (p[:, 0] < W) & (p[:, 1] < H)
    m = (dist < tol) & inside
    coef = np.linalg.lstsq(design(pred[m], order), stars[idx[m], :2], rcond=None)[0]
    p = design(pred, order) @ coef
    print('tol', tol, 'matched', int(m.sum()), 'median residual px', round(float(np.median(dist[m])), 2))
dist, idx = tree.query(p)
m = (dist < 2.0) & (p > 0).all(1) & (p[:, 0] < W) & (p[:, 1] < H)
xy = (stars[idx[m], 0], stars[idx[m], 1])
sky = SkyCoord(ra[m]*u.deg, dec[m]*u.deg)
w = fit_wcs_from_points(xy, sky, projection='TAN', sip_degree=3)
for origin in (0, 1):
    px, py = w.all_world2pix(ra[m], dec[m], origin)
    print('origin', origin, 'median error px', round(float(np.median(np.hypot(px-xy[0], py-xy[1]))), 3))
px, py = w.all_world2pix(ra[m], dec[m], 0)
if np.median(np.hypot(px-xy[0], py-xy[1])) > 0.6:      # fit was 1-based: shift to FITS pixel numbering
    w.wcs.crpix += 1
    print('adjusted CRPIX by 1')
    px, py = w.all_world2pix(ra[m], dec[m], 0)
print('stars used', int(m.sum()), 'final median error px', round(float(np.median(np.hypot(px-xy[0], py-xy[1]))), 3))
c = w.all_pix2world([[(W-1)/2, (H-1)/2]], 0)[0]
print('picture center RA %.4f Dec %.4f' % tuple(c))
for key, v in w.to_header(relax=True).items():
    hdr[key] = v
buf = io.BytesIO(); fits.PrimaryHDU(hdu.data, hdr).writeto(buf)
open('spcc/uv_wcs.fit', 'wb').write(buf.getvalue())
