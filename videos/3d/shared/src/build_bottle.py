"""Builds the Nokkomo bottle meshes (OBJ, Z up, front = -Y, height 1.0, base on z=0).
The shape is measured from the bottle silhouette in the brand's own banner; the label is the untouched
banner crop (label-<flavour>.png), put back on the round body by projecting every vertex into the picture.
Run: python src/build_bottle.py   (from C:/Users/PC/Nokkomo-3D/shared); add --lo for the light set in lo/"""
import subprocess, math, os
import numpy as np
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import sys
LO = '--lo' in sys.argv        # lighter meshes in lo/ (about 1/5 of the triangles)
W, H = 1080, 1840            # label crops
Y0, YTOP = 1752.0, 50.0      # picture rows of base and top, at the bottle's axis
PX = Y0 - YTOP               # pixels per 1.0 of height
D, YC = 16000.0, 440.0       # camera distance and height of the photo, px (near telephoto)
z_of = lambda y: (Y0 - y) / PX

def load(p):
    d = subprocess.check_output(['ffmpeg', '-v', 'error', '-i', p, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'])
    return np.frombuffer(d, np.uint8).reshape(H, W, 3).astype(int)

def silhouette(flavour):
    a = load(os.path.join(HERE, f'label-{flavour}.png')); R, G, B = a[..., 0], a[..., 1], a[..., 2]
    fg = ~((B - R > 45) & (G - R > 10))
    c, h = np.full(H, np.nan), np.full(H, np.nan)
    for y in range(48, 1730):
        l = r = 545
        if not fg[y, l]: continue
        while l > 0 and fg[y, l - 1]: l -= 1
        while r < W - 1 and fg[y, r + 1]: r += 1
        c[y], h[y] = (l + r) / 2, (r - l + 1) / 2
    ok = np.isfinite(h)
    for y in np.where(ok)[0]:                       # drop rows where a dark blob broke the run
        w = h[max(48, y - 80):y + 80]; m = np.nanmax(w)
        if 400 < y < 1640 and h[y] < m * 0.93: ok[y] = False
        if abs(c[y] - 550) > 9: ok[y] = False
    ys = np.where(ok)[0]
    pc = np.polyfit(ys, c[ys], 5)
    return ys, h[ys], (lambda y: np.polyval(pc, np.clip(y, 60, 1725)))

ys, hs, _ = silhouette('passionfruit')
def smooth(v, n):
    k = np.ones(n) / n; p = np.pad(v, n // 2, mode='edge'); return np.convolve(p, k, 'valid')[:len(v)]
def rad(y):                                          # radius in px at picture row y
    return float(np.interp(y, ys, hs_s))
hs_s = np.where((ys > 160), smooth(hs, 25), hs)

def write(name, V, N, UV, F):
    os.makedirs(os.path.join(HERE, 'lo'), exist_ok=True)
    with open(os.path.join(HERE, 'lo' if LO else '', name), 'w') as f:
        f.write('# Nokkomo bottle kit, Z up, front -Y\n')
        for v in V: f.write('v %.6f %.6f %.6f\n' % tuple(v))
        if UV is not None:
            for t in UV: f.write('vt %.6f %.6f\n' % tuple(t))
        for n in N: f.write('vn %.5f %.5f %.5f\n' % tuple(n))
        for a, b, c in F:
            f.write('f ' + ' '.join((f'{i+1}/{i+1}/{i+1}' if UV is not None else f'{i+1}//{i+1}') for i in (a, b, c)) + '\n')
    print(name, len(V), 'verts', len(F), 'tris')

def grid(P, closed_u=True):
    """P: rows x cols x 3 (cols wrap). Returns verts, area-weighted normals, faces. Column 0 repeats as the last one."""
    nr, nc = P.shape[:2]; V = P.reshape(-1, 3); F = []
    for i in range(nr - 1):
        for j in range(nc - 1):
            a, b, c, d = i * nc + j, i * nc + j + 1, (i + 1) * nc + j + 1, (i + 1) * nc + j
            F += [(a, b, c), (a, c, d)]
    F = np.array(F); n = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    keep = np.linalg.norm(n, axis=1) > 1e-14; F, n = F[keep], n[keep]
    N = np.zeros_like(V)
    for k in range(3): np.add.at(N, F[:, k], n)
    N = N.reshape(nr, nc, 3); s = N[:, 0] + N[:, -1]; N[:, 0] = N[:, -1] = s; N = N.reshape(-1, 3)
    N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-20)
    return V, N, F

def lathe(profile, segs=128, disp=None):
    if LO: segs = segs * 3 // 8
    """profile: (radius px, picture row) from the outside bottom, counter-clockwise (outside on the right)."""
    th = np.linspace(-math.pi, math.pi, segs + 1); P = np.zeros((len(profile), segs + 1, 3))
    for i, (r, y) in enumerate(profile):
        for j, t in enumerate(th):
            rr = r - (disp(t, y, r) if disp else 0)
            P[i, j] = (rr * math.sin(t) / PX, -rr * math.cos(t) / PX, z_of(y))
    P[:, -1] = P[:, 0]
    return grid(P)

# ---------------------------------------------------------------- label body (outer skin + base)
LTOP = 526.0
prof = [(0, Y0 - 10), (250, Y0 - 10), (318, Y0), (340, Y0 - 3), (358, Y0 - 11), (374, Y0 - 24)]
prof += [(rad(y), y) for y in np.arange(1718, LTOP, -32.0 if LO else -13.0)] + [(rad(LTOP), LTOP)]
A, M = 57.5, 74.0                                    # beyond 74 deg the back repeats the 57.5..74 strip: dots only, no text
th = sorted(set(np.round(np.concatenate([np.linspace(-A, A, 45 if LO else 93), np.arange(A, 180, (M - A) / (4 if LO else 9)), -np.arange(A, 180, (M - A) / (4 if LO else 9)), [-180, 180]]), 5)))
def fold(t):
    s, a = (1 if t >= 0 else -1), abs(t)
    if a > M:
        p = (a - M) % (2 * (M - A)); a = M - p if p <= M - A else A + (p - (M - A))
    return s * a
P = np.zeros((len(prof), len(th), 3))
for i, (r, y) in enumerate(prof):
    for j, t in enumerate(np.radians(th)):
        P[i, j] = (r * math.sin(t) / PX, -r * math.cos(t) / PX, z_of(y))
P[:, -1] = P[:, 0]
V, N, F = grid(P)
for fl in ('lemon', 'strawberry', 'passionfruit'):
    cen = silhouette(fl)[2]; UV = []
    for (r, y) in prof:
        for t in th:
            a = math.radians(fold(t)); g = D / (D - r * math.cos(a))
            u, v = cen(y) + r * math.sin(a) * g, YC + (y - YC) * g
            if y > 1700: u = cen(1725) + (0.95 if abs(a) > 0.9 else 1.0) * r * math.sin(a) * g
            if r < 300: v = 1779.0                   # underside
            v = max(v, LTOP + 3)                     # stay below the collar line of the photo
            UV.append((u / W, 1 - v / H))
    write(f'bottle-body-{fl}.obj', V, N, UV, F)

# ---------------------------------------------------------------- inner wall (seen only when the lid is open)
R0 = rad(LTOP); t = 26
inner = [(R0 * 0.62, 372), (R0 * 0.62, 400)] + [(min(rad(y) - t, R0 * 0.62 + (y - 400) * 2.4), y) for y in np.arange(425, 1700, 25)] + [(320, 1716), (0, 1722)]
V, N, F = lathe([(r, y) for r, y in inner]); write('bottle-inner.obj', V, N, None, F)

# ---------------------------------------------------------------- collar: neck ring, tear band, deck with the opening, side tab
RC = rad(440.0) + 1
collar = [(RC - 30, 540), (RC - 1, LTOP + 1), (RC + 1.5, LTOP - 1), (RC + 1.5, 428), (RC - 1, 424), (RC - 9, 423), (RC - 9, 418), (RC - 1, 417), (RC + 1, 414), (RC + 1, 378), (RC - 1, 375), (RC - 9, 374), (RC - 9, 370),
          (RC - 26, 369), (R0 * 0.62 + 16, 369), (R0 * 0.62 + 14, 352), (R0 * 0.62 + 10, 347), (R0 * 0.62 + 4, 347), (R0 * 0.62, 352), (R0 * 0.62, 374)]
V, N, F = lathe(collar)
def box(x0, x1, y0, y1, r0, r1):                     # x, depth (y), picture rows
    c = np.array([[x / PX, yy / PX, z_of(r)] for x in (x0, x1) for yy in (y0, y1) for r in (r1, r0)])
    q = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    Vb, Nb, Fb = [], [], []
    for f in q:
        p = c[list(f)]; n = np.cross(p[1] - p[0], p[2] - p[0]); n /= np.linalg.norm(n)
        if np.dot(n, p.mean(0) - c.mean(0)) < 0: p = p[::-1]; n = -n
        k = len(Vb); Vb += list(p); Nb += [n] * 4; Fb += [(k, k + 1, k + 2), (k, k + 2, k + 3)]
    return np.array(Vb), np.array(Nb), np.array(Fb)
for b in (box(-RC - 60, -RC + 12, -24, 24, 380, 398), box(-RC - 60, -RC - 34, -24, 24, 397, 424)):
    F = np.vstack([F, b[2] + len(V)]); V = np.vstack([V, b[0]]); N = np.vstack([N, b[1]])
write('bottle-collar.obj', V, N, None, F)

# ---------------------------------------------------------------- lid: dome with the thumb ledge, dimple, hollow inside
def disp(t, y, r):
    a = abs(math.degrees(t)); d = 0
    if a < 72 and 232 < y < 356:
        g = math.cos(a / 72 * math.pi / 2) ** 0.8; f = (y - 232) / 9 if y < 241 else (1 - (y - 241) / 115) ** 1.4
        d += 40 * g * max(0, f)
    x = r * math.sin(t)
    if a < 90: d += 9 * max(0, 1 - ((x / 132) ** 2 + ((y - 154) / 40) ** 2)) ** 1.0
    return d
top = [(rad(y), y) for y in list(np.arange(356, 242, -7.0)) + [241, 238, 235, 232, 229, 224] + list(np.arange(217, 100, -6.0))]
r1, y1 = top[-1]                                     # close the crown with an ellipse through the last silhouette point
b = y1 - 51; crown = []
for k in range(1, 15):
    p = (1 - k / 14)
    crown.append((r1 * p, 51 + b * p ** 2.35))
lid_out = [(RC - 3, 368), (RC + 0.5, 366), (RC + 0.5, 361)] + top + crown
lid_in = [(max(0, r - 24), y + 20) for r, y in reversed(crown)] + [(r - 24, y + 14) for r, y in reversed(top) if y < 345] + [(RC - 24, 368)]
V, N, F = lathe(lid_out, 192, disp)
# the inside: no ledge, a plain offset
Vi, Ni, Fi = lathe([(r - (34 if 215 < y < 330 else 0), y) for r, y in lid_in] + [(RC - 3, 368)], 192)
F = np.vstack([F, Fi + len(V)]); V = np.vstack([V, Vi]); N = np.vstack([N, Ni])
write('bottle-lid.obj', V, N, None, F)
print('radius max %.4f  neck %.4f  opening %.4f  deck z %.4f  hinge (0, %.4f, %.4f)  label z 0..%.4f' % (max(hs_s) / PX, RC / PX, R0 * 0.62 / PX, z_of(369), RC / PX, z_of(367), z_of(LTOP)))
