from common import *
import shutil
base = W + '/Ha-OIII/calibration'
bias = master(sorted(glob.glob(base + '/biases/*.fit')))
dark = master(sorted(glob.glob(base + '/darks/*.fit')))
fl = [raw(f)[0] - bias for f in sorted(glob.glob(base + '/flats/*.fit'))]
flat = np.median(np.stack(fl), 0).astype('float32')
# per-channel normalisation (keeps each colour channel's native response, corrects vignetting/dust only)
fn = np.empty_like(flat)
for (r, c) in [(0,0),(0,1),(1,0),(1,1)]:
    p = flat[r::2, c::2]
    ctr = p[p.shape[0]//4:3*p.shape[0]//4, p.shape[1]//4:3*p.shape[1]//4]
    fn[r::2, c::2] = p / ctr.mean()
# hot/cold pixel map from master dark (per colour plane, vs 5x5 median)
hot = np.zeros(dark.shape, bool)
for (r, c) in [(0,0),(0,1),(1,0),(1,1)]:
    p = dark[r::2, c::2].astype('float32')
    m = cv2.medianBlur(p, 5)
    d = p - m
    mad = 1.4826 * np.median(np.abs(d - np.median(d)))
    hot[r::2, c::2] = np.abs(d) > 8*mad
    print('plane', r, c, 'dark median', np.median(p), 'dark MAD sigma', round(mad,2), 'flagged', int(hot[r::2, c::2].sum()))
print('flat norm min/max', fn.min(), fn.max())
for k in ['Ha-OIII', 'SII-OIII']:
    d = W + '/%s/calibration/masters' % k
    os.makedirs(d, exist_ok=True)
    write_fits(d + '/master_bias.fit', bias)
    write_fits(d + '/master_dark_180s.fit', dark)
    write_fits(d + '/master_flat_channel_normalised.fit', fn)
    write_fits(d + '/hot_pixel_map.fit', hot.astype('float32'))
np.savez_compressed(os.path.expanduser('~/scratch/rs/masters.npz'), dark=dark, flat=fn, hot=hot)
print('hot total', int(hot.sum()))
