"""Clay set: desert terrain, cracking counter (S5), sky relief, and the rolling wave (S7). Everything is a grid with its own texture. python gen_set.py [what...]"""
import sys, numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
from scipy.spatial import cKDTree
from tl import *
Q = 1                                       # 2 = finer grids and textures for the final
X0, X1, YB, YF = -1.0, 1.0, 0.42, -0.46
def srgb(*c): return np.array(c, float) / 255
TEAL, TEALD, CREAM, LEMON, LEMOND, CORAL = srgb(74, 160, 152), srgb(38, 112, 116), srgb(250, 238, 208), srgb(255, 214, 44), srgb(245, 178, 24), srgb(236, 106, 84)
NAVY = srgb(48, 66, 128)
SAND, SANDL, SANDD, RUST = srgb(233, 173, 100), srgb(246, 204, 138), srgb(196, 122, 62), srgb(186, 88, 48)
def noise2(shape, s, seed, wrap=False):
    g = gaussian_filter(np.random.default_rng(seed).standard_normal(shape), s, mode='wrap' if wrap else 'reflect'); return g / g.std()
_nf = {}
def field(seed, scale, x, y):               # smooth value noise at any x, y (metres), about -1..1
    if seed not in _nf: _nf[seed] = np.random.default_rng(seed).uniform(-1, 1, (64, 64))
    g = _nf[seed]; u, v = np.asarray(x) / scale + 200, np.asarray(y) / scale + 200; i, j = np.floor(u).astype(int), np.floor(v).astype(int); a, b = u - i, v - j; a, b = a * a * (3 - 2 * a), b * b * (3 - 2 * b)
    return (g[i % 64, j % 64] * (1 - a) + g[(i + 1) % 64, j % 64] * a) * (1 - b) + (g[i % 64, (j + 1) % 64] * (1 - a) + g[(i + 1) % 64, (j + 1) % 64] * a) * b
def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def mixc(a, b, k): return a * (1 - k[..., None]) + b * k[..., None]
def save_grid(name, V, UV, wrap=False):
    r, c = V.shape[:2]; idx = np.arange(r * c).reshape(r, c) + 1
    f = np.stack([idx[:-1, :-1], idx[:-1, 1:], idx[1:, 1:], idx[1:, :-1]], -1).reshape(-1, 4)
    with open(f'mesh/{name}.obj', 'w') as o:
        o.write('\n'.join(['v %.5f %.5f %.5f' % tuple(v) for v in V.reshape(-1, 3).tolist()])); o.write('\n')
        o.write('\n'.join(['vt %.5f %.5f' % tuple(v) for v in UV.reshape(-1, 2).tolist()])); o.write('\n')
        o.write('\n'.join(['f %d/%d %d/%d %d/%d %d/%d' % (a, a, b, b, c_, c_, d, d) for a, b, c_, d in f.tolist()])); o.write('\n')
def save_tex(name, C): Image.fromarray((np.clip(C, 0, 1) * 255 + .5).astype(np.uint8)).save(f'tex/{name}.png')

# ---------------------------------------------------------------- counter: path q from the wall over the front edge and down its face
RE = 0.035; QF = YB - (YF + RE); QE = QF + RE * np.pi / 2; QM = QE + 0.24
def cpath(q):                               # -> y, z, ny, nz
    q = np.asarray(q, float); a = np.clip((q - QF) / RE, 0, np.pi / 2)
    y = np.where(q < QF, YB - q, YF + RE - RE * np.sin(a)); z = np.where(q < QF, 0, -RE + RE * np.cos(a)) - np.maximum(0, q - QE)
    return y, z, -np.sin(a), np.cos(a)
def flat_mask(x, y):                        # 1 where Noki, the bowl and the bottle stand: no dunes there
    return ss(0.40, 0.26, np.abs(x - 0.02)) * ss(0.24, 0.13, y)
def dunes(x, y):
    def ridge(cx, cy, w, l, h, a):          # one dune: soft windward side, sharp crest, steep lee
        ca, sa = np.cos(a), np.sin(a); u = (x - cx) * ca + (y - cy) * sa; v = -(x - cx) * sa + (y - cy) * ca; u = u + 0.10 * np.sin(v * 9 + cx * 7) * w * 4
        f = np.where(u < 0, np.clip(1 + u / w, 0, 1) ** 1.6, np.clip(1 - u / (w * .55), 0, 1) ** 1.25); return h * f * np.exp(-(v / l) ** 2)
    d = np.maximum.reduce([ridge(-0.42, 0.20, 0.30, 0.24, 0.17, 0.5), ridge(0.50, 0.26, 0.30, 0.22, 0.20, 2.5), ridge(0.02, 0.37, 0.26, 0.30, 0.10, 1.2), ridge(-0.50, -0.26, 0.22, 0.16, 0.085, -0.4), ridge(0.52, -0.20, 0.24, 0.18, 0.095, 2.9), ridge(-0.85, 0.05, 0.3, 0.4, 0.2, 0.2), ridge(0.86, 0.05, 0.3, 0.4, 0.2, 2.8)])
    m = 1 - flat_mask(x, y); d = d * m
    rip = np.sin((x * 0.8 + y * 0.6 + 0.03 * field(3, 0.13, x, y)) * 2 * np.pi / 0.026)
    return d + (0.0022 * rip + 0.004 * field(4, 0.07, x, y)) * ss(0.012, 0.05, d) + 0.0015 * field(5, 0.035, x, y)
_r = np.random.default_rng(12); _g = 0.082
CELLS = np.array([(i * _g + (j % 2) * _g / 2 + _r.uniform(-.34, .34) * _g, j * _g * .9 + _r.uniform(-.34, .34) * _g) for i in range(-14, 15) for j in range(-9, 8)])
TREE = cKDTree(CELLS); TILT = _r.uniform(-1, 1, (len(CELLS), 2)); CR = _r.uniform(0, 1, len(CELLS))
def cells(x, q):
    w = 0.010; xx = x + w * field(21, 0.05, x, q); yy = YB - q + w * field(22, 0.05, x, q)
    d, i = TREE.query(np.stack([xx, yy], -1), k=2); a, b = CELLS[i[..., 0]], CELLS[i[..., 1]]
    e = ((b - a) / np.linalg.norm(b - a, axis=-1, keepdims=True)); mid = (a + b) / 2; edge = np.abs(((mid - np.stack([xx, yy], -1)) * e).sum(-1)); return i[..., 0], edge
def kitchen_color(x, q):
    c = np.broadcast_to(TEAL, x.shape + (3,)).copy(); y, z, *_ = cpath(q); c = mixc(c, TEALD, 0.20 * ss(-.4, 1, field(31, 0.09, x, q)))
    r = np.random.default_rng(77); chips = r.uniform((X0, 0), (X1, QE), (900, 2)); cols = np.stack([CREAM, LEMON, CORAL, TEALD, CREAM])[r.integers(0, 5, 900)]
    d, i = cKDTree(chips).query(np.stack([x, q], -1)); size = r.uniform(.003, .0085, 900)[i]; ang = np.arctan2(q - chips[i][..., 1], x - chips[i][..., 0]); rad = size * (1 + .32 * np.sin(3 * ang + i) + .16 * np.sin(5 * ang + 2 * i))
    c = mixc(c, cols[i], ss(0.0012, -0.0004, d - rad) * .92)
    face = ss(QE + 0.030, QE + 0.034, q); c = mixc(c, CREAM * .97, face); return c
def desert_color(x, q):
    y, z, *_ = cpath(q); h = dunes(x, y); c = mixc(np.broadcast_to(SAND, x.shape + (3,)), SANDL, ss(-.2, 1, field(33, 0.16, x, q)) * .55); c = mixc(c, SANDL, ss(.03, .16, h) * .6)
    rip = np.sin((x * 0.8 + y * 0.6 + 0.03 * field(3, 0.13, x, y)) * 2 * np.pi / 0.026); c = mixc(c, SANDD, .22 * ss(0.012, 0.05, h) * ss(.1, 1, -rip))
    s = -z + 0.012 * field(35, 0.12, x, q * 0) + 0.004 * field(36, 0.03, x, q); k = ss(QE - .02, QE + .004, q)
    bands = [SANDL, SANDD, CREAM, RUST, SAND, srgb(140, 62, 44), SANDL, RUST]; b = np.zeros_like(c); edges = [0.03, 0.052, 0.066, 0.094, 0.112, 0.14, 0.165, 0.2]
    b[:] = bands[0]
    for e, col in zip(edges, bands[1:]): b = mixc(b, col, ss(e - .0015, e + .0015, s))
    return mixc(c, b, k)
def counter_state(p, x, q, conf=False):
    """kitchen -> desert, plate by plate from Noki's feet outwards. p = pose (float); p >= 60 is the finished desert"""
    y, z, ny, nz = cpath(q); i, e = cells(x, q); cx, cy = CELLS[i][..., 0], CELLS[i][..., 1]
    ta = S['crack'] + 2.0 + np.hypot(cx, (cy + .05) * 1.1) * 9.5 + 1.6 * CR[i]; a = p - ta
    on = a >= 0; crk = np.clip((a + 2.2) / 2.2, 0, 1); full = np.clip(a / 3, 0, 1)
    dn = dunes(x, y); rise = np.clip((p - ta - 0.6) / 4.2, 0, 1); rise = np.where(rise < 1, rise * (1 + .55 * np.sin(np.pi * rise)), 1); fm = 1 - ss(.012, .05, dn)          # plates stay visible only in the flat part
    hop = np.where((a >= 0) & (a < 1), .016, np.where((a >= 1) & (a < 2), .006, 0)); tilt = (TILT[i][..., 0] * (x - cx) + TILT[i][..., 1] * (y - cy)) * (.10 * full + np.where((a >= 0) & (a < 1), .35, 0))
    w = 0.0008 + 0.0042 * full; gap = ss(w + .0022, w * .55, e); curl = 0.0045 * ss(.016, .002, e) * full
    vis = fm * rise + (1 - rise); h = dn * rise + (hop + tilt + curl) * vis - gap * crk * (.006 + .013 * full) * vis
    h = h * np.where(q > QF, np.clip(1 - (q - QF) / .05, 0, 1), 1)
    ck, cd = kitchen_color(x, q), desert_color(x, q); col = np.where(on[..., None], cd * (.93 + .12 * CR[i])[..., None], ck * (1 - .10 * crk[..., None])); col = mixc(col, srgb(92, 44, 30), gap * crk * vis * .9)
    pale = ss(.02, .004, e) * full * vis * .5; col = mixc(col, srgb(252, 226, 176), pale); return h, col
def counter_mesh(name, p, xl, xr, nx, nq, tex=None, amp=None):
    q = np.concatenate([np.linspace(0, QF - .02, nq - 26), np.linspace(QF - .02, QM, 27)[1:]]); u = np.linspace(0, 1, nx); xl, xr = np.broadcast_to(xl, q.shape), np.broadcast_to(xr, q.shape)
    x = xl[:, None] + (xr - xl)[:, None] * u[None]; qq = np.broadcast_to(q[:, None], x.shape); y, z, ny, nz = cpath(qq)
    h = counter_state(p, x, qq)[0] if p >= S['crack'] else 0 * x
    V = np.stack([x, y + ny * h, z + nz * h], -1); save_grid(name, V, np.stack([(x - X0) / (X1 - X0), 1 - qq / QM], -1))
def counter_tex(name, p, res=0.0025):
    res /= Q; x, q = np.meshgrid(np.arange(X0, X1, res) + res / 2, np.arange(0, QM, res) + res / 2); c = kitchen_color(x, q) if p < S['crack'] else counter_state(p, x, q)[1]; save_tex(name, c)

# ---------------------------------------------------------------- desert sky: coils of plasticine, mesas and a rolled-up sun, as a relief in front of y = YB
SUN = (-0.165, 0.60, 0.125)
def sky():
    nx, nz = 420 * Q, 280 * Q; ZT = 1.35; x, z = np.meshgrid(np.linspace(X0, X1, nx), np.linspace(-.02, ZT, nz)); r = np.hypot(x - SUN[0], z - SUN[1])
    def rel(x, z):
        r = np.hypot(x - SUN[0], z - SUN[1]); f = z + .055 * np.sin(x * 5.2 + 1) + .03 * np.sin(x * 11 + 2) + .02 * field(41, .2, x, z); near = ss(.34, .13, r); f = f * (1 - near) + (r * 1.0 + .5) * near
        n = f / .044; k = np.floor(n); fr = n - k; coil = np.sqrt(np.clip(1 - (2 * fr - 1) ** 2, 0, 1)); h = .012 * coil
        stops = [srgb(255, 214, 128), srgb(252, 184, 92), srgb(246, 150, 74), srgb(236, 118, 70), srgb(214, 92, 74), srgb(168, 70, 86)]
        t = np.clip((k * .044 - .18) / .95 * 5 + .5 * (np.sin(k * 12.9) * .9), 0, 4.999); t = np.where(near > .5, np.clip((r - .12) * 9, 0, 4.9), t); i = t.astype(int); st = np.array(stops); col = st[i] * (1 - (t - i))[..., None] + st[i + 1] * (t - i)[..., None]
        col = col * (.80 + .20 * coil[..., None])
        for (off, hh, ww, c, d) in [(.6, .20, .23, srgb(206, 104, 62), .02), (1.9, .125, .31, srgb(222, 132, 74), .034)]:     # mesas
            m = hh * (.62 + .38 * np.sign(np.sin(x / ww * 2 * np.pi * .5 + off * 3)) * np.abs(np.sin(x / ww * 2 * np.pi * .5 + off * 3)) ** .25) + .010 * field(43 + int(off), .05, x, x * 0); k2 = ss(.004, -.004, z - m); h = np.where(z < m, d + .006 * np.clip((m - z) / .012, 0, 1) ** .5, h); col = mixc(col, c, k2); st2 = ss(.5, 1, np.sin(z / .021 * 2 * np.pi * .5 + x * 3)); col = mixc(col, c * .82, k2 * st2 * .6)
        s = ss(SUN[2] + .003, SUN[2] - .003, r); a = np.arctan2(z - SUN[1], x - SUN[0]); sp = np.sin((r / .026 - a / (2 * np.pi)) * 2 * np.pi); sun = .030 + .007 * np.sqrt(np.clip(1 - (r / SUN[2]) ** 2, 0, 1)) * 2 + .004 * sp; h = h * (1 - s) + sun * s; col = mixc(col, mixc(np.broadcast_to(srgb(255, 236, 120), x.shape + (3,)), srgb(255, 196, 40), ss(.0, .9, -sp)), s)
        return h, col
    h, _ = rel(x, z); V = np.stack([x, YB + .052 - h, z], -1)[:, ::-1]; UV = np.stack([(x - X0) / (X1 - X0), (z + .02) / (ZT + .02)], -1)[:, ::-1]; save_grid('sky', V, UV)
    res = .0025 / Q; tx, tz = np.meshgrid(np.arange(X0, X1, res), np.arange(ZT, -.02, -res)); save_tex('sky', rel(tx, tz)[1])

# ---------------------------------------------------------------- the wave: one ribbon (profile u, path v) from the front face over the counter, round the corner and up the wall
PROF = np.array([(-2.9, -.03), (-2.4, -.015), (-1.9, .05), (-1.4, .20), (-.95, .46), (-.52, .76), (-.1, .96), (.30, 1.0), (.64, .88), (.86, .64), (.90, .40), (.78, .25), (.63, .30), (.60, .46), (.56, .62), (.38, .74), (.14, .70), (-.03, .50), (-.05, .27), (.08, .10), (.34, .02), (.66, .05), (.95, .13), (1.22, .05), (1.5, .075), (1.8, .015), (2.15, 0)])
def catmull(P, n):
    t = np.linspace(0, len(P) - 1, n); i = np.minimum(t.astype(int), len(P) - 2); f = (t - i)[:, None]; g = lambda k: P[np.clip(k, 0, len(P) - 1)]
    a, b, c, d = g(i - 1), g(i), g(i + 1), g(i + 2); return .5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f ** 2 + (3 * b - a - 3 * c + d) * f ** 3)
RC = 0.11
def wpath(n):                               # -> y, z, ny, nz, frontline offset, size
    a = np.linspace(0, 1, n); L1, L2, L3, L4, L5 = .16, RE * np.pi / 2, (YB - RC) - (YF + RE), RC * np.pi / 2, 1.02; T = np.cumsum([0, L1, L2, L3, L4, L5]); s = a * T[-1]; y = np.zeros(n); z = np.zeros(n); ny = np.zeros(n); nz = np.zeros(n)
    m = s <= T[1]; y[m] = YF; z[m] = -RE - .16 + s[m]; ny[m] = -1
    m = (s > T[1]) & (s <= T[2]); b = (s[m] - T[1]) / RE; y[m] = YF + RE - RE * np.cos(b); z[m] = -RE + RE * np.sin(b); ny[m] = -np.cos(b); nz[m] = np.sin(b)
    m = (s > T[2]) & (s <= T[3]); y[m] = YF + RE + s[m] - T[2]; nz[m] = 1
    m = (s > T[3]) & (s <= T[4]); b = (s[m] - T[3]) / RC; y[m] = YB - RC + RC * np.sin(b); z[m] = RC - RC * np.cos(b); ny[m] = -np.sin(b); nz[m] = np.cos(b)
    m = s > T[4]; y[m] = YB; z[m] = RC + s[m] - T[4]; ny[m] = -1
    off = np.where(z < .001, skew_counter(y), np.where(y < 0, skew_counter(YF), skew_wall(np.maximum(0, z)) - .40 * (YB - y)))
    k = np.interp(s, [0, T[1], T[2], T[2] + .14, T[2] + .36, T[3] - .10, T[4], T[4] + .25, T[5]], [.03, .06, .115, .20, .255, .225, .125, .125, .10]); k = gaussian_filter(k, n / 60)
    return s, y, z, ny, nz, off, k
def wave_amp(p): return keys(p / P, [(6.33, .35), (6.75, .85), (7.05, 1.0), (8.4, 1.0)], 'smooth')
def cut_x(p, y, z=0): return front(p) + (skew_counter(y))
def wave(p, nu=150, nv=130):
    nu *= Q; nv *= Q; s, y, z, ny, nz, off, k = wpath(nv); A = wave_amp(p); C = catmull(PROF, nu); f = front(p); g = np.random.default_rng(900 + p)
    d, h = C[:, 0][:, None], C[:, 1][:, None]; K = (k * (.55 + .45 * A))[None]; Hh = (k * A)[None]
    line = f + off + .018 * np.sin(s * 9 + p * .55) + .012 * np.sin(s * 23 - p * .8)
    lob = 1 + .10 * np.sin(s * 15 - p * .6) + .06 * np.sin(s * 34 + p * 1.1); body = np.clip(h, 0, 1); hh = h * np.where(h > .03, lob[None], 1)
    dd = d * K + .03 * body * np.sin(s * 19 + p)[None] * K / .25; nn = hh * Hh
    x = line[None] + dd; w = ss(.30, .9, d); yy, zz = np.broadcast_to(y, x.shape), np.broadcast_to(z, x.shape); on = (np.abs(zz) < .002)
    base = np.where(on, dunes(x, yy), 0) * w * ss(-RE, .03, yy - YF - RE)[()] + np.where((yy > .3) & (zz > .05), .022, 0) * w
    # boil: lumps that ride with the clay, pressed anew every pose
    b = .0050 * field(61, .055, x - line[None] * .6 + .13 * p, np.broadcast_to(s, x.shape)) + .0032 * field(62, .022, np.broadcast_to(C[:, :1] * .2 + p * .37, x.shape), np.broadcast_to(s, x.shape)); nn = nn + base + b * np.clip(body * 5, 0, 1) + .001
    V = np.stack([x, yy + ny[None] * nn, zz + nz[None] * nn], -1); u = np.linspace(0, 1, nu); UV = np.stack(np.broadcast_arrays(u[:, None], (s / s[-1])[None]), -1); save_grid(f'wav_{p}', V[::-1], UV[::-1])
    return V, C
def wave_tex():
    W, H = 1400 * Q, 900 * Q; u, v = np.meshgrid((np.arange(W) + .5) / W, 1 - (np.arange(H) + .5) / H); s = v * wpath(50)[0][-1]; n = len(PROF) - 1; i = u * n
    sm = wpath(200); yy = np.interp(v, np.linspace(0, 1, 200), sm[1]); zz = np.interp(v, np.linspace(0, 1, 200), sm[2]); wall = ss(.05, .09, zz) * ss(.2, .3, yy)
    warp = .42 * field(71, .16, s, i * .04) + .20 * field(72, .055, s, i * .03); j = i + warp * ss(2.2, 4.2, i) * ss(25, 22, i); start = mixc(np.broadcast_to(TEAL, u.shape + (3,)), NAVY, wall); end = mixc(np.broadcast_to(SAND, u.shape + (3,)), srgb(236, 128, 72), wall)
    stops = [(0, None), (3.3, TEALD), (3.75, None), (4.35, srgb(150, 212, 200)), (4.6, None), (5.15, TEALD), (5.45, LEMOND), (5.8, LEMON), (6.35, CREAM), (6.7, LEMON), (7.4, LEMOND), (7.65, LEMON), (8.2, CREAM), (9.0, srgb(255, 250, 238)), (12.2, CREAM), (13.0, LEMON), (13.8, LEMOND), (14.4, CREAM), (15.0, srgb(250, 170, 90)), (15.6, SANDL), (16.4, srgb(236, 128, 72)), (17.1, SANDL), (17.7, CORAL), (18.4, SAND), (19.2, SANDD), (19.7, SANDL), (20.4, 'E')]
    c = start.copy()
    for t, col in stops[1:]:
        k = ss(t - .045, t + .045, j); cc = start if col is None else end if isinstance(col, str) else np.broadcast_to(col, u.shape + (3,)); c = c * (1 - k[..., None]) + cc * k[..., None]
    c = c * (.95 + .07 * np.sin(j * 9)[..., None] * ss(3, 5, i)[..., None] * ss(20, 18, i)[..., None]); save_tex('wave', c)
def wave_bump():                            # thumbprints and the drag of fingers along the stripes, in the wave's own u, v
    W, H = 2000 * Q, 2800 * Q; T = np.asarray(Image.open('tex/thumb0.png').convert('L')).astype(float) / 255; n = T.shape[0]
    u, v = np.meshgrid((np.arange(W) + .5) / W, (np.arange(H) + .5) / H); A = T[(v * 13 * n).astype(int) % n, (u * 8 * n).astype(int) % n]; B = T[(v * 5.3 * n + 311).astype(int) % n, (u * 3.4 * n + 97).astype(int) % n]
    s = v * 2.2; i = u * (len(PROF) - 1); j = i + .42 * field(71, .16, s, i * .04) + .20 * field(72, .055, s, i * .03); g = np.sin(j * 15 + 1.5 * field(73, .11, s, i * .2)); amp = .5 + .5 * field(74, .14, s, i * .12)
    h = .5 + .32 * (A - T.mean()) + .30 * (B - T.mean()) + .085 * g * amp; Image.fromarray((np.clip(h, 0, 1) * 255).astype(np.uint8)).save('tex/wave_b.png')
def foam(p):                                # clay balls on the lip and thrown off the crest; UV picks the colour
    s, y, z, ny, nz, off, k = wpath(400); A = wave_amp(p); f = front(p); r = np.random.default_rng(300); B = []
    n = 230; vv = r.uniform(.10, .97, n); kind = r.uniform(0, 1, n); ph = r.uniform(0, 1, n); sz = r.uniform(.25, 1, n) ** 1.7; jit = r.uniform(-1, 1, (n, 3)); col = r.integers(0, 5, n)
    for q in range(n):
        j = int(vv[q] * 399); K = k[j] * (.55 + .45 * A); H = k[j] * A; line = f + off[j] + .018 * np.sin(s[j] * 9 + p * .55) + .012 * np.sin(s[j] * 23 - p * .8)
        if kind[q] < .60:                   # sits on the lip and rolls over it
            t = (ph[q] + p * .17) % 1; C = catmull(PROF, 270); g = int(np.interp(t, [0, 1], [5.6, 11.4]) / 26 * 269); d, h = C[g]; rad = (.012 + .022 * sz[q]) * (k[j] / .255) ** .6 * np.sin(np.pi * np.clip(t * 1.15 + .02, 0, 1)) ** .4
            dn, hn = d * K, h * H + rad * .45
        else:                               # thrown: up, over and forward
            t = (ph[q] + p * .125) % 1; rad = (.006 + .012 * sz[q]) * (1 - .55 * t) * (k[j] / .255) ** .5; dn = K * (.1 + 1.5 * t); hn = H * (1.0 + 1.5 * t - 2.1 * t * t) + .01
        rad *= min(1, .3 + A); B.append((line + dn + .02 * jit[q, 0], y[j] + ny[j] * hn + .015 * jit[q, 1], z[j] + nz[j] * hn, rad, col[q]))
    balls(f'foam_{p}', B, 800 + p)
_a, _b = np.meshgrid(np.linspace(0, np.pi, 13), np.linspace(0, 2 * np.pi, 21)[:-1], indexing='ij')
_SPH = np.stack([np.sin(_a) * np.cos(_b), np.sin(_a) * np.sin(_b), np.cos(_a)], -1)
PAL = [srgb(255, 252, 244), LEMON, srgb(255, 252, 244), srgb(255, 240, 170), srgb(255, 252, 244), SANDL, SAND, SANDD]
def balls(name, B, seed=0):
    r = np.random.default_rng(seed); r_, c_ = _SPH.shape[:2]; V = []; T = []; F = []; o = 1
    for (x, y, z, rad, c) in B:
        sq = r.uniform(.88, 1.12, 3); w = r.uniform(-1, 1, (3, 3)) * 1.6; ph = r.uniform(0, 6, 3); V.append((_SPH * rad * sq * (1 + .055 * np.sin(_SPH @ w.T * 2 + ph).sum(-1, keepdims=True)) + (x, y, z)).reshape(-1, 3)); T.append(((c + .5) / 8, .5)); i = np.arange(r_ * c_).reshape(r_, c_); j = np.roll(i, -1, 1)
        F.append(np.stack([i[:-1], i[1:], j[1:], j[:-1]], -1).reshape(-1, 4) + o); o += r_ * c_
    with open(f'mesh/{name}.obj', 'w') as g:
        g.write('\n'.join('v %.5f %.5f %.5f' % tuple(v) for v in np.concatenate(V).tolist()) + '\n' + '\n'.join('vt %.4f %.4f' % t for t in T) + '\n')
        for k, f in enumerate(F, 1): g.write('\n'.join('f %d/%d %d/%d %d/%d %d/%d' % (a, k, b, k, c, k, d, k) for a, b, c, d in f.tolist()) + '\n')
# ---------------------------------------------------------------- wall tiles: thick, hand-cut, each with its own colour, thumbprint and tilt
TW = 0.0875; YT = 0.418
_u, _v = np.meshgrid(np.array([-1, -.985, -.93, -.84, -.5, 0, .5, .84, .93, .985, 1.]), np.array([-1, -.985, -.93, -.84, -.5, 0, .5, .84, .93, .985, 1.]))
_rr = np.clip((np.maximum(np.abs(_u), np.abs(_v)) - .80) / .2, 0, 1); _TV = np.stack([_u * TW * .497, -.013 * np.sqrt(np.clip(1 - _rr ** 2.2, 0, 1)), _v * TW * .497], -1); _TV[..., 1] += np.where(_rr >= 1, .012, 0)
_tr = np.random.default_rng(31); TILES = [((i + .5 * 0) * TW, .044 + j * TW) for i in range(-11, 12) for j in range(15)]; TILES = [t for t in TILES if not (-.30 < t[0] < -.05 and .52 < t[1] < .79)]; TJ = _tr.uniform(-1, 1, (len(TILES), 6)); TC = _tr.integers(0, 8, len(TILES)); TD = _tr.uniform(-1, 1, (len(TILES), 11, 11)); TD = np.array([gaussian_filter(t, 2.2) for t in TD]) * 3.2
def tile_atlas():
    n = 128 * 2; cols = [srgb(46, 70, 142), srgb(38, 58, 124), srgb(56, 84, 158), srgb(42, 64, 132), srgb(34, 52, 112), srgb(50, 92, 150), srgb(44, 66, 138), srgb(66, 100, 172)]; A = np.zeros((n, n * 8, 3))
    for k, c in enumerate(cols): A[:, k * n:(k + 1) * n] = c * (1 + .06 * noise2((n, n), 14, k)[..., None] + .02 * noise2((n, n), 3, 50 + k)[..., None])
    save_tex('tiles', A); B = np.asarray(Image.open('tex/thumb0.png')).astype(float) / 255; B = np.concatenate([B[(k // 4) * 512:(k // 4) * 512 + 512, (k % 4) * 256:(k % 4) * 256 + 512] if (k % 4) < 3 else B[(k // 4) * 512:(k // 4) * 512 + 512, 512:1024] for k in range(8)], 1); Image.fromarray((B * 255).astype(np.uint8)).save('tex/tiles_b.png')
def _rot(ax, a): c, s = np.cos(a), np.sin(a); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]]) if ax == 0 else np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]]) if ax == 1 else np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
def tiles(name, p):
    V = []; T = []; F = []; o = 1; n = _u.size; r_, c_ = _u.shape; i = np.arange(n).reshape(r_, c_); q = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)
    for t, (x, z) in enumerate(TILES):
        j = TJ[t]; R = _rot(0, .020 * j[0]) @ _rot(2, .024 * j[1]) @ _rot(1, .016 * j[2]); d = np.array([0, -.0035 * abs(j[3]), 0]); sc = 1.
        if S['crack'] <= p < S['wave']:
            a = int(p - (44.2 + 5.2 * np.hypot(x * 1.1, z - .30) + 1.6 * (j[4] + 1) / 2 + (1.2 if z < .1 else 0)) + 100) - 100
            if a >= 3: continue
            if a == -1: R = _rot(1, .10 * j[5]) @ R; d[1] -= .004
            if a == 0: R = _rot(0, .42) @ _rot(1, .25 * j[5]) @ R; d += (0, -.024, -.012)
            if a == 1: R = _rot(0, 1.2) @ _rot(1, .6 * j[5]) @ R; d += (.01 * j[5], -.060, -.13)
            if a == 2: R = _rot(0, 2.4) @ _rot(1, 1.1 * j[5]) @ R; d += (.02 * j[5], -.085, -.40)
            if z + d[2] < .03: continue
        elif S['wave'] <= p < S['hero']:        # rolled on by the wave: each one flips over, pops proud of the wall and settles
            g = [k for k in range(S['wave'], p + 1) if (x - front(k) - skew_wall(z)) < -.035]
            if not g: continue
            a = p - g[0]; ang = (2.3, .85, -.28, .10, -.04, 0)[min(a, 5)]; R = _rot(2, ang) @ R; d += (0, (-.050, -.052, -.020, .002, -.004, 0)[min(a, 5)], 0); sc = (.80, 1.12, 1.05, .98, 1, 1)[min(a, 5)]
        v = _TV.copy(); v[..., 1] += .0016 * TD[t] * (_rr < 1); v = (v * sc).reshape(-1, 3) @ R.T + np.array([x, YT, z]) + d; V.append(v); k = TC[t]; T.append(np.stack([(k + .03 + .94 * (_u + 1) / 2) / 8, .03 + .94 * (_v + 1) / 2], -1).reshape(-1, 2)); F.append(q + o); o += n
    if not V: V, T, F = [np.array([[0, 9, 9], [.001, 9, 9], [0, 9, 9.001], [.001, 9, 9.001]])], [np.zeros((4, 2))], [np.array([[1, 2, 4, 3]])]
    with open(f'mesh/{name}.obj', 'w') as g: g.write('\n'.join('v %.5f %.5f %.5f' % tuple(v) for v in np.concatenate(V).tolist()) + '\n' + '\n'.join('vt %.4f %.4f' % tuple(v) for v in np.concatenate(T).tolist()) + '\n' + '\n'.join('f %d/%d %d/%d %d/%d %d/%d' % (a, a, b, b, c, c, d, d) for a, b, c, d in np.concatenate(F).tolist()) + '\n')
if __name__ == '__main__':
    what = sys.argv[1:] or ['static', 'crack', 'wave']
    if 'static' in what:
        save_tex('pal', np.repeat(np.repeat(np.array(PAL)[None], 8, 0), 8, 1)); counter_mesh('kit', 0, X0, X1, 80, 60); counter_tex('kit', 0, .0014); counter_mesh('des', 90, X0, X1, 420 * Q, 210 * Q); counter_tex('des', 90); sky(); tile_atlas(); tiles('til', 0)
    if 'crack' in what:
        for p in range(S['crack'], S['dry']): counter_mesh(f'crk_{p}', p + .5, X0, X1, 400 * Q, 200 * Q); counter_tex(f'crk_{p}', p + .5, .003)
    if 'tiles' in what or 'crack' in what:
        for p in range(S['crack'], S['dry']): tiles(f'til_{p}', p)
    if 'tiles' in what or 'wave' in what:
        for p in range(S['wave'], S['hero']): tiles(f'til_{p}', p)
    if 'wave' in what:
        wave_tex(); wave_bump()
        nq = 170 * Q; q = np.concatenate([np.linspace(0, QF - .02, nq - 26), np.linspace(QF - .02, QM, 27)[1:]]); y = cpath(q)[0]
        for p in range(S['wave'], S['wave'] + 26):
            wave(p); foam(p); k = np.interp(-y, [-YB, -.3, .05, .3, -YF], [.12, .2, .25, .2, .11]); xc = front(p) + skew_counter(y)
            counter_mesh(f'kit_{p}', 0, np.minimum(X0, xc - .1), xc - .35 * k, 90, nq); counter_mesh(f'des_{p}', 90, np.minimum(X1, xc + .35 * k), np.maximum(X1, xc + .5), 300 * Q, nq)
    if 'foam' in what:
        wave_bump()
        for p in range(S['wave'], S['wave'] + 26): foam(p)
    print('done', what)
