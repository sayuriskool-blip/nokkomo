"""All acting, object states and the camera, pose by pose (12 a second); camera on 24. Writes data.pipe and times.json. Pose table = the exposure sheet."""
import json, numpy as np
from tl import *
import gen_set as G
NP = 120; MARKS = json.load(open('marks.json'))
REST = dict(at=(0, 0, 0), yaw=0, roll=0, pitch=0, sq=1, lean=(0, 0, 0), bend=(0, 0, 0), head=(0, 0, 0), wl=(34, 0, -8), wr=(34, 0, -8), tl=0, tr=0, fl=(0, 0, 0, 0), fr=(0, 0, 0, 0), gape=0, bw=1, tong=0, dry=0, gaze=(0, 0), wide=1, lid=0, lidt=0, low=0, eyes=0, hair=(0, 0))
sheet = {}                                  # pose -> changes. A pose holds until something else is written; keys not named go back to rest
def E(p, **k): sheet[p] = k
def both(a, b=None): return dict(wl=a, wr=b or a)
# ---- 1 the show opens: arms wide, then all that grandeur for a dry noodle brick
WIDE = dict(sq=1.04, bend=(-5, 0, 0), head=(-8, 4, 0), **both((98, 14, 0)), wide=1.03, gaze=(0, .2))
E(0, **WIDE); E(1, **{**WIDE, 'sq': 1.025, 'head': (-7, 5, 0)}); E(2, **{**WIDE, 'head': (-6, -5, 0), 'wl': (92, 18, 0), 'wr': (104, 12, 0)})
E(3, sq=.90, bend=(6, 0, 0), head=(9, 0, 0), **both((52, 62, 0)), eyes=1)                                                             # gather
E(4, sq=1.07, bend=(4, 0, 0), head=(6, -8, -8), wl=(80, 52, 0), wr=(74, 58, 0), gaze=(0, -.6), wide=1.08); E(5, sq=1.0, bend=(6, 0, 0), head=(8, -9, -8), wl=(72, 54, 0), wr=(68, 58, 0), gaze=(0, -.7), wide=1.05); E(6, sq=1.01, bend=(6, 0, 0), head=(7, -9, -6), wl=(74, 54, 0), wr=(70, 58, 0), gaze=(0, -.7))
E(7, sq=1.0, bend=(0, 0, 0), head=(-5, 7, 5), wl=(74, 52, 0), wr=(66, 52, 0), low=.25)                                                # look at the audience: "right?"
E(8, sq=.92, lean=(0, 5, 0), bend=(-3, 0, 10), head=(-2, 8, 14), wr=(70, -30, 0), wl=(60, 30, 0), eyes=1); E(9, sq=1.08, lean=(3, -7, 0), bend=(4, 0, -14), head=(-6, -8, -10), wr=(112, 70, 0), wl=(48, 0, 0)); E(10, sq=1.03, lean=(3, -8, 0), bend=(5, 0, -18), head=(-5, -9, -12), wr=(96, 96, 0), wl=(42, -8, 0))
# ---- 2 noodles: stretch, slap, fold, three times. 2, 4, 8, 16 strands
for c in range(3):
    q = 11 + 3 * c; s = 1 if c % 2 else -1
    E(q, sq=1.06, bend=(-5, 0, 0), head=(-6, 7 * s, 4 * s), **both((92, 24, 0)), wide=1.04)
    E(q + 1, sq=.88, bend=(9, 0, 0), head=(10, 3 * s, 0), **both((44, 52, 0)), gaze=(0, -.5), lid=.55 if c == 2 else 0)
    E(q + 2, sq=1.03, bend=(0, 0, 0), head=(-2, -5 * s, -3 * s), **both((66, 84, 0)), gaze=(0, -.2))
E(19, sq=1.09, bend=(-7, 0, 0), head=(-9, 6, 0), **both((98, 16, 0)), eyes=1)
# ---- 3 the knife hops by itself; Noki conducts
for i in range(9):
    p = 20 + i; dn = i % 2 == 1; s = 1 if (i // 2) % 2 else -1
    E(p, at=(0, .02, 0), sq=.92 if dn else .985, bend=(5 if dn else 0, 0, 4 * s), head=((9 if dn else -4), 9 * s, 10 * s), wl=((44, 45, 0) if dn else ((128, 28, 0) if s > 0 else (92, 30, 0))), wr=((44, 45, 0) if dn else ((92, 30, 0) if s > 0 else (128, 28, 0))), gaze=(0, -.5), lid=.35 if dn else 0)
E(28, at=(0, .02, 0), sq=1.02, bend=(-4, 0, 0), head=(-8, -8, 0), wl=(120, 20, 0), wr=(120, 20, 0), eyes=1)
# ---- 4 the egg: whisper, wind up, one clean chop
E(29, at=(0, .02, 0), sq=.97, bend=(9, 0, 0), head=(6, 6, 0), **both((40, 50, 0)), gaze=(0, -.8), wide=1.05); E(30, at=(0, .02, 0), sq=.96, bend=(9, 0, 0), head=(6, -5, 0), **both((40, 54, 0)), gaze=(0, -.8), wide=1.05)
E(31, at=(0, .02, 0), sq=1.03, bend=(-3, 0, -14), head=(3, -4, 8), wr=(118, 20, 0), wl=(40, 40, 0), gaze=(0, -.8), lid=.25, lidt=-9)
E(32, at=(0, .02, 0), sq=1.045, bend=(-7, 0, -20), head=(4, -6, 14), wr=(156, 10, 0), wl=(34, 30, 0), gaze=(0, -.9), lid=.42, lidt=-12); E(33, at=(0, .02, 0), sq=1.05, bend=(-8, 0, -22), head=(5, -5, 16), wr=(162, 6, 0), wl=(32, 30, 0), gaze=(0, -.9), lid=.45, lidt=-12)
E(34, at=(0, .012, 0), sq=.86, bend=(9, 0, 34), head=(5, 3, -28), wr=(16, 104, 0), wl=(88, -25, 0), eyes=2, gape=.9, tr=-10); E(35, at=(0, .012, 0), sq=.975, bend=(3, 0, 18), head=(-2, 4, -14), wr=(14, 98, 0), wl=(82, -20, 0), eyes=2, gape=.35)
E(36, at=(0, .02, 0), sq=1.0, bend=(0, 0, 0), head=(4, 6, 0), wr=(72, 40, 0), wl=(72, 40, 0), wide=1.12, gaze=(0, -.6)); E(37, at=(0, .02, 0), sq=1.02, bend=(3, 0, 0), head=(3, 8, 0), **both((80, 44, 0)), wide=1.1, gaze=(0, -.6)); E(38, at=(0, .02, 0), sq=1.03, bend=(1, 0, 0), head=(-3, 9, 0), **both((84, 40, 0)), eyes=1)
# ---- 5a still talking ... and it dries
E(39, sq=1.03, head=(-6, 6, 8), wl=(92, 24, 0), wr=(56, 30, 0)); E(40, sq=1.0, head=(-4, 5, 6), wl=(86, 28, 0), wr=(50, 30, 0)); E(41, sq=1.0, head=(-3, -6, -6), wl=(54, 28, 0), wr=(88, 26, 0)); E(42, sq=.99, head=(-1, -6, -5), wl=(50, 28, 0), wr=(80, 26, 0))
E(43, sq=.985, bend=(2, 0, 0), head=(2, 3, 2), **both((50, 32, 0)), lid=.14, lidt=3, gape=.40)                                              # the sentence falters
E(44, sq=.97, bend=(3, 0, 0), head=(5, 4, 0), **both((44, 34, 0)), lid=.30, lidt=5, gape=.02); E(45, sq=.985, bend=(3, 0, 0), head=(2, 5, 0), **both((40, 34, 0)), lid=.36, lidt=6, gape=.44, tong=.30, dry=1)                     # lips stick, smack
E(46, at=(0, 0, .008), sq=.99, bend=(0, 0, 0), head=(9, 1, 0), **both((66, 8, 0)), lid=.28, lidt=6, gaze=(0, -1), gape=.16, fl=(.004, 0, -.002, -9), fr=(-.004, 0, -.002, -9))                                                     # the ground moves
E(47, sq=.90, bend=(6, 0, 0), head=(9, 2, -5), **both((52, 18, 0)), lid=.40, lidt=7, gaze=(0, -1), gape=.36, tong=.45, dry=1); E(48, sq=.95, bend=(5, 0, -3), head=(4, 4, -12), **both((38, 14, 0)), lid=.45, lidt=8, gaze=(-.5, -.3), gape=.05)
E(49, sq=.96, bend=(6, 0, -2), head=(1, 5, -8), **both((30, 12, 0)), lid=.47, lidt=8, gaze=(-.3, -.3), gape=.48, tong=.85, dry=1); E(50, sq=.95, bend=(7, 0, 0), head=(3, 5, -3), **both((24, 10, 0)), lid=.66, lidt=8, gaze=(0, -.4), gape=.40, tong=1, dry=1)
E(51, sq=.965, bend=(8, 0, 0), head=(1, 4, 2), **both((19, 9, 0)), lid=.50, lidt=9, gaze=(0, -.4), gape=.60, tong=1, dry=1)
# ---- 5b the dry face
DRY = dict(lid=.52, lidt=9, gape=.6, tong=1, dry=1, bend=(8, 0, 0), sq=.95, gaze=(0, -.4), **both((16, 8, 0)))
E(52, **{**DRY, 'head': (0, 4, 4), 'gape': .5, 'sq': .98}); E(53, **{**DRY, 'head': (2, 6, 2)}); E(54, **{**DRY, 'head': (3, 7, 0), 'gape': .68}); E(55, **{**DRY, 'head': (3, 7, 0), 'gape': .5}); E(56, **{**DRY, 'head': (3, 7, 0), 'gape': .68, 'lid': .56}); E(57, **{**DRY, 'head': (4, 6, 0), 'gape': .5, 'lid': .68})
E(58, **{**DRY, 'head': (-5, 5, 0), 'gape': .3, 'sq': 1.0, 'bend': (-3, 0, 0), 'lid': .42}); E(59, **{**DRY, 'head': (10, 6, 0), 'gape': 1.0, 'sq': .88, 'bend': (13, 0, 0), 'eyes': 2, 'lid': 0}); E(60, **{**DRY, 'head': (7, 7, 0), 'gape': .8, 'sq': .92, 'eyes': 2, 'lid': 0})   # cough: dust
E(61, **{**DRY, 'head': (4, 8, 0), 'gape': .6}); E(62, **{**DRY, 'head': (5, 9, 0), 'gape': .56, 'lid': .60}); E(63, **{**DRY, 'head': (6, 10, 0), 'gape': .6, 'lid': .62, 'sq': .935})
# ---- 6 the bottle, the mint
E(64, **{**DRY, 'head': (5, 9, 6), 'lid': .6}); E(65, **{**DRY, 'head': (0, 4, 22), 'lid': .25, 'lidt': 4, 'gape': .5, 'sq': 1.03, 'bend': (3, 0, 0), 'gaze': (.8, 0), 'wl': (40, -10, 0), 'wr': (40, -10, 0)})
E(66, **{**DRY, 'head': (1, 6, 30), 'lid': 0, 'wide': 1.1, 'gape': .42, 'sq': 1.0, 'bend': (3, 0, 5), 'gaze': (1, 0), 'wl': (34, -6, 0), 'wr': (34, -6, 0)}); E(67, **{**sheet[66], 'sq': .985}); E(68, **{**sheet[66], 'head': (0, 8, 31)}); E(69, **{**sheet[66], 'head': (-3, 8, 32), 'gaze': (1, .4)})
E(70, gape=.75, tong=.4, dry=1, head=(-14, 6, 26), gaze=(.8, .9), wide=1.08, sq=.96, bend=(-3, 0, 5), **both((40, -8, 0))); E(71, gape=1.05, tong=.25, dry=1, head=(-15, 4, 17), gaze=(.4, .8), wide=1.05, sq=1.05, bend=(2, 0, 4), **both((52, -14, 0)))
E(72, gape=1.05, tong=.1, dry=0, head=(-8, 3, 12), sq=1.03, bend=(5, 0, 2), **both((48, -10, 0))); E(73, gape=0, head=(9, 3, 19), sq=.90, bend=(5, 0, 0), eyes=1, **both((26, 14, 0))); E(74, gape=0, head=(2, 2, 21), sq=.985, wide=1.12, **both((30, 6, 0))); E(75, gape=0, head=(1, 4, 22), sq=1.0, wide=1.13, **both((30, 6, 0)))
# ---- 7 the wave
E(76, sq=.98, wide=1.14, head=(2, 3, 0), **both((36, 10, 0)), gape=.06, bw=.7); E(77, sq=1.03, wide=1.15, head=(0, -3, 0), **both((42, 10, 0)), gape=.06, bw=.7); E(78, sq=.80, head=(11, 0, 0), bend=(8, 0, 0), **both((50, -34, 0)), eyes=2)
E(79, at=(0, 0, .05), sq=1.15, head=(-13, 0, 0), bend=(-6, 0, 0), **both((140, 0, 20)), gape=1.1, bw=1.1, fl=(0, 0, -.005, -25), fr=(0, 0, -.005, -25)); E(80, sq=.90, head=(-6, 4, -14), **both((120, 6, 10)), gape=.8, bend=(0, 0, 6)); E(81, sq=1.02, head=(-6, 6, -34), bend=(0, 0, 10), wl=(70, -6, 0), wr=(104, 0, 0), gape=.7, gaze=(-1, .3), wide=1.12)
E(82, sq=1.0, head=(-7, 8, -36), bend=(0, 0, 11), wl=(66, -6, 0), wr=(98, 0, 0), gape=.85, gaze=(-1, .4), wide=1.14); E(83, sq=.90, yaw=8, head=(0, 5, -26), wl=(56, -26, 0), wr=(56, -26, 0), gape=.3, gaze=(-1, 0)); E(84, sq=.79, yaw=18, head=(8, 0, -8), **both((52, -36, 0)), gape=.12, bw=.7, wide=1.14, gaze=(-.4, .5))
E(85, sq=1.17, yaw=26, head=(-10, 0, 0), **both((132, 0, 10)), gape=.8, fl=(0, .01, -.006, -25), fr=(0, -.01, -.006, -25)); E(86, sq=.86, yaw=34, lean=(8, -10, 0), head=(-2, 9, -8), wl=(96, 10, 0), wr=(108, -10, 0), gape=.7, eyes=0, fl=(.018, 0, 0, 0), fr=(-.018, 0, 0, 0)); E(87, sq=1.0, yaw=38, lean=(5, 9, 0), head=(-4, -8, -12), wl=(110, 8, 0), wr=(88, -8, 0), gape=.9, eyes=1, fl=(.018, 0, 0, 0), fr=(-.018, 0, 0, 0))
E(88, sq=1.03, yaw=34, lean=(4, -7, 0), head=(-5, 7, -14), wl=(92, 8, 0), wr=(112, -8, 0), gape=.95, eyes=1, fl=(.018, 0, 0, 0), fr=(-.018, 0, 0, 0)); E(89, sq=1.0, yaw=24, lean=(-6, 4, 0), head=(-4, -5, -10), wl=(112, 0, 0), wr=(100, 0, 0), gape=.9, eyes=1, fl=(.012, 0, 0, 0), fr=(-.012, 0, 0, 0)); E(90, sq=1.05, yaw=12, lean=(-8, -3, 0), head=(-4, 3, -4), **both((116, 0, 0)), gape=.8, fl=(.006, -.01, 0, 14), fr=(-.006, -.01, 0, 14))
E(91, sq=1.09, yaw=6, lean=(-4, 0, 0), head=(4, 0, 0), **both((126, 0, 0)), gape=.5, gaze=(0, -.7)); E(92, sq=.81, yaw=0, bend=(8, 0, 0), head=(9, 0, 0), **both((64, 20, 0)), gape=0, eyes=2); E(93, sq=1.07, bend=(-2, 0, 6), head=(-4, 4, 18), wl=(84, 10, 0), wr=(54, 10, 0), gape=.5, gaze=(1, .2)); E(94, sq=1.0, bend=(0, 0, 9), head=(-3, 6, 30), wl=(104, 14, 0), wr=(46, 10, 0), gape=.7, gaze=(1, .2))
E(95, sq=1.01, bend=(0, 0, 10), head=(-4, 7, 33), wl=(110, 10, 0), wr=(44, 8, 0), gape=.6, gaze=(1, .3), wide=1.05); E(96, sq=1.0, bend=(0, 0, 9), head=(-8, 6, 28), wl=(104, 10, 0), wr=(44, 8, 0), gape=.45, gaze=(.8, .8), wide=1.08); E(97, sq=.99, bend=(0, 0, 6), head=(-11, 5, 22), wl=(88, 12, 0), wr=(44, 10, 0), gape=.4, gaze=(.7, 1), wide=1.1); E(98, sq=1.03, bend=(-2, 0, 4), head=(-10, 5, 16), wl=(80, 14, 0), wr=(48, 10, 0), gape=.7, gaze=(.5, .8), wide=1.1)
E(99, sq=.98, head=(0, 2, 4), **both((60, 30, 0)), eyes=1); E(100, sq=.89, bend=(6, 0, 0), head=(8, 0, 0), **both((50, 60, 0)), eyes=1)
# ---- 8 proud chef, chef's kiss, one slurp, and the show starts again
PROUD = dict(sq=1.05, bend=(-6, 0, -5), head=(-10, -9, -4), wl=(84, 48, 0), wr=(56, -34, 0), eyes=1)
E(101, **{**PROUD, 'sq': 1.06, 'wl': (98, 40, 0)}); E(102, **{**PROUD, 'sq': 1.02, 'wl': (80, 50, 0)}); E(103, **PROUD); E(104, **{**PROUD, 'head': (-11, -8, -4)}); E(105, **{**PROUD, 'sq': 1.04, 'head': (-9, -10, -4)})
E(106, sq=.94, bend=(6, 0, 6), head=(9, -14, -13), wl=(40, 10, 0), wr=(34, 118, 0), eyes=1, bw=.7, gape=.04); E(107, sq=.93, bend=(7, 0, 7), head=(11, -15, -14), wl=(38, 10, 0), wr=(32, 120, 0), eyes=1, bw=.65, gape=.10)
E(108, sq=1.04, bend=(-5, 0, -8), head=(-11, 7, 8), wl=(56, 0, 0), wr=(116, 28, 0), eyes=1, gape=.85, tr=-12); E(109, sq=1.04, bend=(-6, 0, -9), head=(-10, 9, 9), wl=(58, 0, 0), wr=(110, 30, 0), eyes=1, gape=.75); E(110, sq=1.015, bend=(-5, 0, -8), head=(-9, 9, 8), wl=(58, 0, 0), wr=(108, 30, 0), eyes=1, gape=.35)
E(111, sq=.97, bend=(5, 0, 0), head=(12, 0, 0), **both((56, 40, 0)), wide=1.08, gaze=(0, -1)); E(112, sq=.93, bend=(12, 0, 0), head=(12, 0, 0), **both((70, -20, 0)), gape=.5, bw=.62, gaze=(0, -.8)); E(113, sq=.95, bend=(12, 0, 0), head=(10, 3, 0), **both((76, -24, 0)), gape=.5, bw=.62, eyes=2); E(114, sq=1.0, bend=(8, 0, 0), head=(6, -3, 0), **both((80, -24, 0)), gape=.4, bw=.62, eyes=2)
E(115, sq=.88, bend=(3, 0, 0), head=(7, 0, 0), **both((40, 20, 0)), eyes=1); E(116, sq=1.05, bend=(-3, 0, 0), head=(-6, 0, 0), **both((74, 20, 0)), eyes=1, gape=.6); E(117, sq=1.07, bend=(-6, 0, 0), head=(-9, 3, 0), **both((104, 12, 0)), gape=.5, wide=1.05); E(118, **{**WIDE, 'sq': 1.05, 'gape': .5}); E(119, **{**WIDE, 'gape': .75})
CUTS = {0, 11, 20, 29, 39, 64, 76}
LOCK = {34, 35, 43, 44, 45, 46, 47, 48, 49, 50, 51} | set(range(52, 80)) | {84, 91, 92, 99, 100, 106, 107} | set(range(108, 120))     # beak set by hand
F = {k: [] for k in REST}; pv = None; hair = np.zeros(2); JIT = json.load(open('jitter.json'))          # the hand jitter is frozen: changing one pose leaves all others as they are
for p in range(NP):
    d = {**REST, **sheet[p]}
    if p not in LOCK:                       # the beak opens on the syllable
        t = p / P; on = [m for m in MARKS if t - .035 <= m[0] < t + 1 / P - .035]; held = [m for m in MARKS if m[0] < t and m[0] + m[1] > t + .05]
        d['gape'] = (.55 + .35 * JIT[p][0]) if on else (.42 if held else .06)
        d['bw'] = [1.0, .8, 1.08][p % 3] if on else 1
    if 76 <= p <= 91 and p not in LOCK: d['gape'] = max(d['gape'], sheet[p].get('gape', 0))
    if p in CUTS or pv is None: hair[:] = 0 if p else (2, 3); dl = dr = 0
    else:
        h0, h1 = np.array(pv['head'], float), np.array(d['head'], float); bz = (d['at'][2] - pv['at'][2]) * 260 + (d['sq'] - pv['sq']) * 95; dn = (h1[0] + d['bend'][0]) - (h0[0] + pv['bend'][0])
        hair = np.array([-.75 * dn + .75 * bz, -.8 * (h1[1] - h0[1]) - .55 * (h1[2] - h0[2])]) * .9 - .38 * hair; dl, dr = .28 * (d['wl'][0] - pv['wl'][0]) - .3 * dl, .28 * (d['wr'][0] - pv['wr'][0]) - .3 * dr
    d['hair'] = tuple(np.clip(hair + np.array([16, 9]) * (float(np.clip((p - 45) / 7, 0, 1)) if p < 66 else 0), -26, 26)); d['tl'] += float(np.clip(dl, -24, 24)); d['tr'] += float(np.clip(dr, -24, 24))
    j = np.array(JIT[p][1:]) * (0 if p in (0, 118, 119) else 1)              # the animator's fingers: nothing is ever quite the same twice
    pv = {**d}; d['roll'] += .7 * j[0]; d['head'] = tuple(np.array(d['head'], float) + .7 * j[1:4]); d['sq'] = d['sq'] * (1 + .005 * j[4]); d['wl'] = tuple(np.array(d['wl'], float) + (1.2 * j[5], 0, 0))
    for k in REST: F[k].append(d[k])
for p in range(64, 76): F['at'][p] = (-.024, 0, 0)          # room for the bottle's open lid beside the face
# last pose = first pose
for k in REST: F[k][119] = F[k][0] if k != 'gape' else F[k][0] * .9

# ---- the wave under Noki's feet, and everything the wave folds away or pulls out
PC = G.catmull(G.PROF, 400); WS = G.wpath(600)
def wave_h(p, x, y):                        # height of the wave's back above the counter at x, y (0 when it is not there)
    if p < S['wave']: return 0.0, -9
    m = np.argmin(np.where(WS[2] > -.001, np.abs(WS[1] - y), 9) + np.where(WS[2] > .02, 9, 0)); k = WS[6][m]; A = G.wave_amp(p); K = k * (.55 + .45 * A); d = (x - front(p) - WS[5][m]) / K
    back = PC[:np.argmax(PC[:, 1])]; h = np.interp(d, back[:, 0], back[:, 1]) if d < back[-1, 0] else 0; return max(0, h) * k * A, d
OVER = [.42, 1.36, .84, 1.09, .97, 1.0]
def grow(p, x, y, z=0, lead=.95):           # -> (h, z): squash and height of a kitchen thing; h = 0 not there yet
    if p < S['wave']: return (1.0, 0.0) if p < 60 else (0.0, 0.0)
    if p >= S['hero']: return 1.0, 0.0
    for q in range(S['wave'], p + 1):
        d = (x - front(q) - (G.skew_counter(y) if z == 0 else G.skew_wall(z))) / (.24 if z == 0 else .11)
        if d < -lead: return OVER[min(p - q, 5)], (wave_h(p, x, y)[0] if z == 0 else 0.0)
    return 0.0, 0.0
def gone(p, x, y):                          # -> (h, tip): a desert thing in front of the wave leans back, is pressed flat, is rolled over
    if p < S['wave']: return 1.0, 0.0
    d = (x - front(p) - G.skew_counter(y)) / .24
    return (0.0, 0.0) if d < .95 else (float(np.interp(d, [.95, 1.5, 2.3], [.45, .85, 1])), float(np.interp(d, [.95, 1.7, 2.6], [38, 16, 0])))
def dry_out(p, p0):                         # a kitchen thing shrivels: (h, tip) from pose p0
    a = p - p0; return (1.0, 0.0) if a < 0 else [(.86, 5), (1.12, -7), (.62, 12), (.30, 20)][a] if a < 4 else (0.0, 0.0)
def sprout(p, p0): a = p - p0; return 0.0 if a < 0 else OVER[min(a, 5)]
O = {k: [] for k in ('pot', 'cup', 'bowl', 'cac', 'bca', 'grass', 'lamp', 'on', 'clk', 'win', 'btl', 'k', 'ups', 'mint', 'bub', 'dust', 'tw', 'brick', 'knife', 'steam')}
POT, CUP, BOWL, BTL, CAC, BCA = (-.275, .17), (.345, .235), (0, -.215), (.180, .09), (-.170, .20), (.205, .19)
BT2 = (.170, -.150)                         # the bottle comes back here, on a chunk of earth, close to the lens
rb = np.random.default_rng(9); BUB = rb.uniform(0, 1, (60, 5))
BUB0 = {74: [(.084, -.12, .150, .0058), (.101, -.12, .163, .0078), (.113, -.12, .182, .0062), (.106, -.12, .204, .0092)], 75: [(.090, -.12, .156, .0050), (.107, -.12, .170, .0070), (.117, -.12, .188, .0086), (.108, -.12, .208, .0070), (.120, -.12, .226, .0100), (.110, -.12, .250, .0066), (.124, -.12, .266, .0112), (.110, -.12, .288, .0080)]}
for p in range(NP):
    kit = p < S['crack']; a = p - S['wave']
    def st(xy, p0, tip=1):
        if p < p0: return (1, 0, 0)
        if p < S['wave']: h, tp = dry_out(p, p0); return (h, tp * tip, 0)
        h, z = grow(p, *xy); return (h, 0, z)
    O['pot'].append(st(POT, 45, -1)); O['cup'].append(st(CUP, 47)); O['btl'].append((1, 0, 0, 0))
    # bowl: stands; from pose 45 the finish turns to sand and it sinks; behind the wave it is thrown up again
    if p < 45: O['bowl'].append((1, 0, 0, 0))
    elif p < S['wave']: b = min(p - 45, 4); O['bowl'].append(((.9, 1.08, .95, .97, .96)[b], (4, -5, -8, -10, -11)[b], (0, -.004, -.014, -.024, -.028)[b], 1))
    else:
        h, z = grow(p, *BOWL); g, tp = gone(p, *BOWL); O['bowl'].append((max(h, .68), 0, z, 0) if h > 0 else (.96 * g, -11 - tp * .4, -.028, 1) if g > 0 else (0, 0, 0, 0))
    O['grass'].append(0 if p < 45 else sprout(p, 45) if p < S['wave'] else gone(p, *BOWL)[0] * (O['bowl'][-1][3]))
    for n, xy, p0 in (('cac', CAC, 48), ('bca', BCA, 49)): g, tp = gone(p, *xy); O[n].append((sprout(p, p0) * g, tp))
    # wall things
    if p < 46: O['clk'].append((1, 0, 0)); O['win'].append((1, 0))
    elif p < S['wave']: a5 = p - 46; O['clk'].append((1, (8, 24, 60, 100)[a5], (-.01, -.07, -.20, -.42)[a5]) if a5 < 4 else (0, 0, 0)); O['win'].append((1, (4, 14, 38, 72)[a5]) if a5 < 4 else (0, 0))
    else: h = grow(p, .235, 0, .36)[0]; O['clk'].append((h, (0 if h == 1 else (h - 1) * 40), 0)); h = grow(p, -.175, 0, .65)[0]; O['win'].append((h, 0))
    # lamp: height offset, swing, light. It drops in at pose 95 and lights with the ting at 98
    if p < 44: O['lamp'].append((0, 0)); O['on'].append(1.0)
    elif p < S['wave']: a5 = p - 44; O['lamp'].append(((0, .03, .12, .3)[a5] if a5 < 4 else 9, (3, -5, 6, 0)[a5] if a5 < 4 else 0)); O['on'].append((.3, .8, .1, 0)[a5] if a5 < 4 else 0)
    else: a5 = p - 94; O['lamp'].append((9 if a5 < 0 else (.26, .03, -.045, .02, -.008, 0, 0)[min(a5, 6)], 0 if a5 < 0 else (0, -9, 8, -6, 4, -2, 1, 0)[min(a5, 7)])); O['on'].append(0 if p < 97 else .35 if p == 97 else 1.35 if p == 98 else 1.0)
    O['k'].append(float(0 if p < 43 else np.clip((p - 43) / 6, 0, 1) if p < S['wave'] else 1 - np.clip((p - 84) / 12, 0, 1)))
    # filling: broth, noodles, nest, egg 1, egg 2, scallions, naruto, nori, lemon (0 = not there, 1 = in place)
    full = [1] * 9; pre = [1, 1, 1, 0, 0, 0, 0, 0, 0]; u = [0] * 9
    if S['crack'] <= p < 45: u = pre
    elif S['wave'] <= p < 111:
        if O['bowl'][-1][3] == 0 and O['bowl'][-1][0] > 0: u = [0 if p < q else (.45, 1.34, .88, 1.06, 1)[min(p - q, 4)] for q in (92, 93, 94, 95, 96, 98, 97, 96, 98)]
    elif 111 <= p < 116: u = [(1, .95, .8, .45, 0)[p - 111]] + [(1, .8, .45, 0, 0)[p - 111]] * 2 + [(1, 1, 0, 0, 0)[p - 111], (1, .9, 0, 0, 0)[p - 111], (1, .6, 0, 0, 0)[p - 111], (1, 1, .5, 0, 0)[p - 111], (1, 1, 0, 0, 0)[p - 111], (1, 1, .4, 0, 0)[p - 111]]
    O['ups'].append(tuple(u))
    # brick of dry noodles: (z, rx, rz, squash) in the bowl; z = 9: away
    O['brick'].append({0: (.064, 24, 12, 1), 1: (.064, 24, 12, 1), 2: (.064, 23, 12, 1), 3: (.058, 24, 12, .86), 4: (.135, 10, 40, 1.12), 5: (.150, -14, 74, 1.04), 6: (.105, -6, 96, 1), 7: (.058, 14, 104, .84), 8: (.066, 20, 104, 1.05), 9: (.064, 20, 104, 1), 10: (.064, 20, 104, 1), 115: (.44, -20, -30, 1.1), 116: (.24, 6, -10, 1.18), 117: (.056, 26, 10, .82), 118: (.068, 23, 12, 1.06), 119: (.064, 24, 12, 1)}.get(p, (9, 0, 0, 1)))
    # mint: x, y, z, rx, ry
    bt = BTL; O['mint'].append({69: (.168, -.155, .268, 60, 0, 0), 70: (.138, -.165, .276, 70, 25, 0), 71: (.042, -.195, .168, 80, 50, 0), 72: (0, -.140, .180, 95, 70, 0)}.get(p, (0, 0, 9, 0, 0, 0)))
    # bubbles from the beak: list of (x, y, z, r)
    bl = []
    if p in BUB0: bl = BUB0[p]
    if 76 <= p < 84:
        for i in range(46):
            b = BUB[i]; q = p - 75.6 - i * .11 + {76: 1.3, 77: .7}.get(p, 0)
            if 0 < q < 7:                       # they leave the beak low, part to both sides and rise beside the face, never over the eyes
                sd = 1 if i % 2 else -1; w = .55 + .75 * b[0]; e = 1 - np.exp(-q * .95); bl.append((sd * (.012 + .175 * w * e), -.150 - .05 * b[1] * e, .160 - .020 * np.sin(np.pi * min(1, q / 2)) + (.020 + .034 * b[2]) * max(0, q - .8), (.007 + .015 * b[3] ** 1.4) * min(1, .45 + q * .35) * (1 if q < 5 else .6)))
        if p < 78: bl = [b for b in bl if abs(b[0]) > .108]          # already beside the face, none on it
    O['bub'].append(tuple(tuple(np.round(b, 4)) for b in bl))
    # tumbleweed: x, y, z hop, turn, k
    if 47 <= p < 52: q = p - 47; O['tw'].append((.42 - .17 * q, .05 - .02 * q, (.05, .0, .045, .0, .04)[q], -100 * q, 1))
    elif 54 <= p < 64: q = p - 54; O['tw'].append((-.36 + .078 * q, .16, (0, .045, .06, .03, 0)[q % 5], 70 * q, 1))
    else: O['tw'].append((0, 0, 9, 0, 1))
    O['dust'].append(())
# ---- dust: puffs are lists of balls, pressed anew every pose
def puff(p0, c, n, r, sp, life, up=.4, seed=1, sx=1):
    g = np.random.default_rng(seed); an = g.uniform(0, 2 * np.pi, n); v = g.uniform(.45, 1, n); z = g.uniform(.2, 1, n)
    for p in range(p0, min(NP, p0 + life)):
        q = (p - p0 + .7) / life; e = 1 - (1 - q) ** 2.2; O['dust'][p] += tuple((round(c[0] + sx * np.cos(an[i]) * v[i] * sp * e, 4), round(c[1] + np.sin(an[i]) * v[i] * sp * e * .7, 4), round(c[2] + z[i] * sp * up * e, 4), round(r * (.5 + v[i]) * (np.sin(np.pi * min(1, q * .9 + .1)) ** .7), 4)) for i in range(n))
puff(46, (0, -.02, .0), 12, .013, .16, 4, .3, 2); puff(47, (-.27, .15, .01), 10, .016, .14, 4, .6, 3); puff(49, (.33, .17, .01), 9, .014, .12, 3, .6, 4); puff(45, (0, -.215, .05), 9, .013, .15, 4, .5, 5)
for sd in (-1, 1):
    g = np.random.default_rng(40 + sd)
    for q, (dx, dz, rr_) in enumerate([(.062, -.050, .55), (.100, -.054, .95), (.132, -.048, .85), (.156, -.036, .5)]):
        O['dust'][59 + q] += tuple((round(sd * (dx + .019 * np.cos(a_)), 4), round(-.150 - .010 * np.sin(a_), 4), round(.150 + dz + .012 * np.sin(a_), 4), round(rr_ * .0145 * g.uniform(.7, 1.2), 4)) for a_ in np.linspace(0, 2 * np.pi, 7)[:-1]) + ((round(sd * dx, 4), -.155, round(.150 + dz, 4), round(rr_ * .017, 4)),)
puff(65, (BT2[0], BT2[1] - .03, .0), 13, .013, .12, 4, .5, 8); puff(80, (0, -.02, 0), 12, .012, .17, 4, .25, 9); puff(92, (0, -.02, 0), 0, .012, .17, 4, .25, 10)
# bottle: out of the sand at 65; the wave rolls over it
for p in range(NP):
    if p < 65: a = p - 48; O['btl'][p] = ((1, 0, 0, 0) if a < 0 else (1, 8 * min(a, 3), -.05 * (a + 1), 0) if a < 4 else (0, 0, 0, 0)) + BTL + (0,)
    elif p < 76:
        a = p - 65; m = (.030, .058, .046, .050, .050, .050)[min(a, 5)]
        O['btl'][p] = ((1.20, .92, 1.05, 1, 1, 1)[min(a, 5)], (0, -4, 3, -1, 0, 0)[min(a, 5)], m, {67: 0, 68: 55, 69: 118}.get(p, 0 if p < 68 else 112)) + BT2 + (m,)
    else:
        g, tp = gone(p, *BT2); h, z = grow(p, *BTL); O['btl'][p] = (g, tp * .5, .05 * g, 0 if p > 77 else 112 if p == 76 else 50) + BT2 + (.05 * g,) if g > 0 else (h, 0, z, 0) + BTL + (0,)
# Noki rides the wave
at = F['at']; ride = {85: (-.02, .13), 86: (-.045, None), 87: (.045, None), 88: (.105, None), 89: (.115, None), 90: (.085, None), 91: (.035, .135)}
for p, (x, z) in ride.items(): at[p] = (x, .0, round(wave_h(p, x, 0)[0] - .012, 4) if z is None else z)
for p in range(79, 100): print(p, 'front %.2f' % front(p), 'noki', at[p], 'wave', [round(v, 2) for v in wave_h(p, at[p][0], 0)], 'bowl', O['bowl'][p][:3], 'pot', O['pot'][p][:1], 'cup', O['cup'][p][:1], 'btl', O['btl'][p][:1], 'clk', O['clk'][p][:1], 'win', O['win'][p][:1])

# ---- camera, 24 a second: position, look, fov, aperture
CAM = []; HAIR = 338; FIT5 = (366, 388)                      # the caption ends at y 320 of 960: hair starts below it, in every shot
def hair_top(p):                            # about where the tips of the hair are
    d = {k: F[k][p] for k in ('at', 'sq', 'head', 'bend', 'lean')}; P = np.array([0, -.005, .318])
    for piv, (a, b) in ((.150, d['head'][:2]), (.085, d['bend'][:2]), (.03, d['lean'][:2])):
        a, b = np.radians(a), np.radians(b); y, z = P[1], P[2] - piv; y, z = y * np.cos(a) - z * np.sin(a), y * np.sin(a) + z * np.cos(a); x = P[0] * np.cos(b) + z * np.sin(b); z = -P[0] * np.sin(b) + z * np.cos(b); P = np.array([x, y, z + piv])
    return P * (1, 1, d['sq']) + np.array(d['at'], float)
def project(c, P, H=960):                   # -> x, y in a 540x960 picture, scale in px a metre
    pos, look, fov = np.array(c[0], float), np.array(c[1], float), float(c[2]); f = look - pos; f /= np.linalg.norm(f); r = np.cross(f, (0, 0, 1)); r /= np.linalg.norm(r); u = np.cross(r, f); v = np.array(P, float) - pos; w = v @ f; k = H / 2 / np.tan(np.radians(fov / 2)) / w; return H * 9 / 32 + v @ r * k, H / 2 - v @ u * k, k
def lifted(c, dz): return (c[0], tuple(np.array(c[1], float) + (0, 0, dz)), c[2], c[3])
def need(c, P, y=HAIR):                     # how far the look point must rise so that P lands at height y
    lo, hi = -.4, .6
    for _ in range(40): m = (lo + hi) / 2; lo, hi = (m, hi) if project(lifted(c, m), P)[1] < y else (lo, m)
    return hi
def ip(a, b, x): return tuple(np.array(a[i], float) * (1 - x) + np.array(b[i], float) * x for i in range(4))
def seg(f0, f1, a, b, ease='smooth', fit=HAIR):
    X = [keys(f, [(f0, 0.), (f1 - 1, 1., ease)]) for f in range(f0, f1)]; c = [ip(a, b, x) for x in X]
    dz = max(need(c[k], hair_top((f0 + k) // 2), fit) for k in range(len(c))) if fit else 0; CAM.extend(lifted(q, dz) for q in c)
C0 = ((.05, -1.12, .435), (.004, -.06, .196), 40, .004); C0 = lifted(C0, need(C0, hair_top(0), 352))
END = ((.02, -1.02, .400), (.004, -.08, .178), 40, .005); END = (END[0], (.004, -.08, .2655), 40, .005)          # frozen look of round 1: the wave and the hero shot hang on it
E1 = ip(C0, ((.045, -1.06, .42), C0[1], 40, .004), 1); E1 = lifted(E1, .024); seg(0, 22, C0, E1, 'out', False)
seg(22, 40, ((-.13, -1.05, .140), (-.005, -.06, .142), 40, .010), ((-.04, -1.0, .135), (0, -.06, .140), 40, .010), 'linear', 388)
seg(40, 58, ((.26, -1.04, .215), (.012, -.10, .092), 39, .008), ((.19, -.99, .205), (.004, -.10, .092), 39, .008), 'linear', 390)
seg(58, 78, ((-.10, -1.07, .175), (0, -.10, .108), 38, .008), ((-.04, -1.00, .170), (0, -.11, .100), 38, .008), 'linear', 396)
from scipy.interpolate import PchipInterpolator
K5 = [(78, (-.20, -1.20, .300, .010, -.02, .185, 42, .004)), (89, (-.150, -1.155, .306, .010, -.02, .184, 42, .004)), (104, (-.050, -1.00, .262, .006, -.05, .200, 39, .007)), (127, (.015, -.82, .222, .004, -.08, .198, 38, .009))]
path = PchipInterpolator([k for k, _ in K5], np.array([v for _, v in K5]))(np.arange(78, 128)); path = [(tuple(v[:3]), tuple(v[3:6]), float(v[6]), float(v[7])) for v in path]
za = max(need(path[f - 78], hair_top(f // 2), FIT5[0]) for f in range(78, 94)); zb = max(need(path[f - 78], hair_top(f // 2), FIT5[1]) for f in range(100, 128))
CAM.extend(lifted(path[f - 78], float(keys(f, [(88, za), (108, zb)]))) for f in range(78, 128))
seg(128, 152, ((.125, -.90, .120), (.098, .0, .165), 38, .005), ((.110, -.85, .115), (.096, .0, .165), 38, .005), 'linear', 372)
W0, W1, W2, W3 = ((.46, -1.22, .235), (-.07, .0, .215), 42, .003), ((.42, -1.42, .34), (-.03, .0, .235), 42, .003), ((.20, -1.38, .44), (.03, -.02, .215), 41, .003), END
t = [152, 170, 184, 203]; W = [[], [], [], []]
for f in range(152, 204):
    for i in range(4): W[i].append([np.interp(f, t, [float(np.ravel(w[i])[j]) for w in (W0, W1, W2, W3)]) for j in range(np.size(W0[i]))])
from scipy.ndimage import gaussian_filter1d, maximum_filter1d
W = [gaussian_filter1d(np.array(q), 5, axis=0, mode='nearest') for q in W]
for i in range(4):                          # land exactly on the last camera
    k = np.linspace(0, 1, 52)[:, None] ** 3; W[i] = W[i] * (1 - k) + np.ravel(np.array(END[i], float))[None] * k
wc = [(tuple(W[0][f]), tuple(W[1][f]), float(W[2][f][0]), float(W[3][f][0])) for f in range(52)]
dz = np.array([need(wc[f], hair_top(76 + f // 2)) for f in range(52)]); dz = gaussian_filter1d(maximum_filter1d(dz, 9, mode='nearest'), 3.5, mode='nearest'); dz *= np.clip((51 - np.arange(52)) / 10, 0, 1)
CAM.extend(lifted(wc[f], dz[f]) for f in range(52))
seg(204, 240, END, C0, 'smooth', False)
for n, p, P in (('noodle low', 12, (0, -.13, .01)), ('stalk', 21, (-.05, -.17, .054)), ('stalk', 27, (-.05, -.17, .054)), ('egg base', 30, (0, -.165, .044)), ('egg base', 38, (0, -.165, .044)), ('beak', 30, (0, -.10, .15)), ('egg top', 30, (0, -.165, .152)), ('tongue', 62, (0, -.12, .115)), ('hero rim', 104, (0, -.33, .10)), ('mint', 70, (.138, -.165, .276))): print(n, p, [round(float(v)) for v in project(CAM[2 * p], P)])
print('hair y by pose:', ' '.join('%d:%d' % (p, project(CAM[2 * p], hair_top(p))[1]) for p in range(NP)))
assert len(CAM) == 240, len(CAM)
def lit(v):
    if isinstance(v, (tuple, list, np.ndarray)): return '(' + ','.join(lit(x) for x in v) + ')' if len(v) else '[]'
    return ('%.4f' % float(v)).rstrip('0').rstrip('.')
def lst(L, seq=False): return '[' + ',\n'.join(('[' + ','.join(lit(x) for x in v) + ']') if seq else lit(v) for v in L) + ']'
with open('data.pipe', 'w') as o:
    o.write('# written by anim.py: one entry per pose (12 a second), cam_ per frame (24 a second)\n')
    for k in REST: o.write(f'N_{k} = {lst(F[k])}\n')
    for k in O:
        if k in ('knife', 'steam'): continue
        o.write(f'O_{k} = {lst(O[k], k in ("dust", "bub"))}\n')
    for i, k in enumerate(('pos', 'look', 'fov', 'ap')): o.write(f'C_{k} = {lst([c[i] for c in CAM])}\n')
    o.write(f'W_front = {lst([front(p) for p in range(NP)])}\n')
    for n, v in dict(POT=POT, CUP=CUP, BOWL=BOWL, BTL=BTL, CAC=CAC, BCA=BCA).items(): o.write(f'{n}_ = {lit(v)}\n')
