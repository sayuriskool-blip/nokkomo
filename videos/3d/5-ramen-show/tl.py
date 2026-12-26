"""Time line shared by picture (gen_set.py, anim.py) and sound (times.json). One pose = 1/12 s."""
import numpy as np
P = 12.0
S = dict(present=0, noodle=11, chop=20, egg=29, crack=39, dry=52, mint=64, wave=76, hero=102, end=120)      # first pose of every shot
def keys(t, ks, ease='smooth'):
    """keys(t, [(t0,v0),(t1,v1,'out'),...]) like Bob's; v may be a tuple"""
    if t <= ks[0][0]: return np.array(ks[0][1], float) if np.ndim(ks[0][1]) else ks[0][1]
    for a, b in zip(ks, ks[1:]):
        if t <= b[0]:
            x = (t - a[0]) / max(1e-9, b[0] - a[0]); e = b[2] if len(b) > 2 else ease
            x = dict(smooth=x * x * (3 - 2 * x), linear=x, out=1 - (1 - x) ** 3, hold=float(x >= 1))[e] if e != 'in' else x ** 3
            if e == 'back': pass
            return np.array(a[1], float) * (1 - x) + np.array(b[1], float) * x if np.ndim(a[1]) else a[1] * (1 - x) + b[1] * x
    v = ks[-1][1]; return np.array(v, float) if np.ndim(v) else v
# the ONE number that drives the wave: x of the crest at y = -0.05, by pose
def front(p):
    return keys(p / P, [(6.33, -1.02), (6.58, -0.80), (6.83, -0.52), (7.083, -0.20), (7.333, 0.07), (7.583, 0.33), (7.833, 0.60), (8.083, 0.88), (8.333, 1.18), (8.5, 1.4)], 'linear')
def skew_counter(y): return 0.40 * (y + 0.05)
def skew_wall(z): return 0.40 * 0.47 + 0.20 * z + 0.10 * z * z
