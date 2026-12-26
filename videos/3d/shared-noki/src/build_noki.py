"""Builds every mesh and texture of the animatable Noki into ../mesh (full) and ../mesh/lo (previews). At rest: head straight, faces -Y.
Run: ../../noki-3d-looks/src/.venv/Scripts/python.exe build_noki.py"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import base
from base import bob_mesh, relax, write_obj, paint, fingerprints, U0, U1, V0, V1, B
M = os.path.join(base.HERE, '..', 'mesh')

def raw(voxel, name):
    v, f = bob_mesh(f"""
_h = sphere(1, segs=64, rings=40) | scale(.122, .102, .103) | move(0, 0, .212)
_b = sphere(1, segs=64, rings=40) | scale(.104, .090, .088) | move(0, 0, .094)
_t = sphere(1, segs=32, rings=20) | scale(0.026, 0.034, 0.015) | rot(28, 0, 0) | move(0, .092, .045)
body = _h | smooth_add(_b, 0.016, voxel_size={voxel}) | smooth_add(_t, 0.012, voxel_size={voxel})
""", name)
    return relax(v, f, 40 if voxel < .003 else 14), f

def lumps(v, uv, png):                                  # the clay look's thumb-pressed skin, as approved
    rng = np.random.default_rng(4); K = rng.normal(size=(26, 3)); K = K/np.linalg.norm(K, axis=1)[:, None]*rng.uniform(45, 150, 26)[:, None]; P = rng.uniform(0, 6.28, 26)
    c = np.array([0, 0, .15]); n = v - c; n /= np.linalg.norm(n, axis=1)[:, None]
    im = Image.open(png).convert('L'); m = np.asarray(im.filter(ImageFilter.GaussianBlur(9 * im.width / 2048))).astype(float) / 255
    i = m[((1 - uv[:, 1]) * (m.shape[0] - 1)).astype(int), (uv[:, 0] * (m.shape[1] - 1)).astype(int)]
    return v + n * (np.sin(v @ K.T + P).sum(1) / 26 * .0075 + np.clip((i - .3) / .4, 0, 1) * .0021)[:, None]

LOOKS = dict(
    fur=dict(black=(13, 13, 17), white=(244, 243, 240), blush=(246, 150, 160), soft=.0012, blush_soft=.0035),
    clay=dict(black=(27, 27, 32), white=(248, 242, 230), blush=(238, 140, 146), blush_soft=.0008),
    toon=dict(black=(46, 46, 50), white=(255, 255, 255), blush=(249, 160, 172), blush_soft=.0004))

def bodies():
    for lo, voxel in ((False, .0024), (True, .0046)):
        v0, f = raw(voxel, 'raw' + ('_lo' if lo else ''))
        # front view projection; the back half looks up the plain black strip above the head (the old mapping let white leak onto neck and lower back)
        x, y, z = v0.T; X = x + np.sign(x) * np.clip(1.5 * (y + .024), 0, .036); Z = z + .30 * (y > 0)
        uv = np.stack([(X - U0) / (U1 - U0), (Z - V0) / (V1 - V0)], 1).clip(0.001, .999)
        # a real hole behind the beak: the mouth is a cavity and no fur grows in it
        def cut(rx, up, dn): h = ((abs(x) / rx) ** 3 + (abs(z - .183) / np.where(z > .183, up, dn)) ** 3 < 1) & (y < 0); return [q for q in f if not all(h[i] for i in q)]
        F = dict(fur=cut(.0262, .0200, .0135), clay=cut(.0235, .0120, .0100), toon=cut(.0235, .0120, .0100))   # keep in step with _hx, _hu, _hd in noki.pipe
        for name, c in LOOKS.items():
            png = os.path.join(M, name + '.png')
            if not lo: paint(png, **c)
            else: Image.open(png).resize((1024, 2048), Image.LANCZOS).save(os.path.join(M, 'lo', name + '.png'))
            v = lumps(v0, uv, png) if name == 'clay' else v0
            write_obj(os.path.join(M, 'lo' if lo else '', name + '.obj'), v, uv, F[name])
        print('body', 'lo' if lo else 'full', len(v0), 'verts', len(f), 'faces')
    p = os.path.join(M, 'clay_bump.png'); fingerprints(p); Image.open(p).save(os.path.join(M, 'lo', 'clay_bump.png'))

def grid_obj(path, P, uv=None, cap=False):
    """P: rows x cols x 3, columns closed. cap: closes the first row."""
    r, c = P.shape[:2]; V = P.reshape(-1, 3); F = [[i*c+j, i*c+(j+1) % c, (i+1)*c+(j+1) % c, (i+1)*c+j] for i in range(r-1) for j in range(c)]
    if cap: F.append([j for j in range(c)][::-1])
    write_obj(path, V, uv.reshape(-1, 2) if uv is not None else V[:, :2] * 0, F)

def beak():
    """Two hollow shells with a round tip. (The old notch: the 4 mm lift of the corners did not shrink toward the tip.)"""
    for lo, (R, C) in ((False, (40, 72)), (True, (20, 40))):
        for name, D, W, H, drop, z0, sgn, deep in (('beak-up', .042, .0325, .0235, .13, 0, 1, .52), ('beak-lo', .0355, .0283, .0185, .17, -.0016, -1, .60)):
            rows = []
            for th in np.linspace(0, np.pi/2, R):
                s = np.sin(th) ** (2 / 1.7); pr = np.cos(th); d = D * s; w, h = W * pr, H * pr ** 1.2; t = .0019 * pr ** .8
                a = np.linspace(0, np.pi, C // 2 + 1); q = np.cos(a); lift = .004 * q * q * pr ** 2 + z0 - drop * d
                o = np.stack([w * q, np.full_like(a, -d), sgn * h * np.sin(a) ** 1.3 + lift], 1)
                b = a[::-1][1:-1]; q = np.cos(b); lift = .004 * q * q * pr ** 2 + z0 - drop * d
                i = np.stack([(w - t) * q, np.full_like(b, -d + t * .9 * s), sgn * (h * deep * np.sin(b) ** 1.3 - .0004) + lift], 1)
                rows.append(np.vstack([o, i]))
            P = np.array(rows)
            if sgn < 0: P = P[:, ::-1]                  # normals outward
            grid_obj(os.path.join(M, 'lo' if lo else '', name + '.obj'), P, cap=True)

def tongue():
    """A slab 1 long toward -Y, rounded at the end, with a groove; UVs from above."""
    R, C = 28, 28; rows, uv = [], []
    for s in np.linspace(0, 1, R):
        w = .0125 * (1 + .12 * np.sin(s * 2.6)) * (max(0, 1 - max(0, (s - .72) / .28) ** 2)) ** .5; h = .0030 * (w / .0125) ** .6 + 1e-5
        a = np.linspace(0, 2 * np.pi, C, endpoint=False); x = w * np.cos(a); z = h * np.sin(a) - (np.sin(a) > 0) * .0011 * np.exp(-(x / .0022) ** 2) * (w / .0125)
        rows.append(np.stack([x, np.full(C, -s), z], 1)); uv.append(np.stack([x / .030 + .5, np.full(C, s * .96 + .02)], 1))
    for lo in ('', 'lo'): grid_obj(os.path.join(M, lo, 'tongue.obj'), np.array(rows), np.array(uv), cap=True)
    W, H = 512, 1024; rng = np.random.default_rng(8)
    y, x = np.mgrid[0:H, 0:W] / np.array([H, W])[:, None, None]; mid = np.exp(-((x - .5) / .05) ** 2)[..., None]
    wet = np.array([.93, .47, .50]) * (1 - .22 * mid); dry = np.array([.80, .60, .53]) * (1 - .25 * mid)
    pts = rng.uniform(0, 1, (30, 2)) * [1, 2]; D = np.stack([np.hypot(x - a, y * 2 - b) for a, b in pts], -1); D.sort(-1)
    crack = (np.clip(1 - (D[..., 1] - D[..., 0]) / .034, 0, 1) ** 1.4)[..., None]
    dry = dry * (1 - .62 * crack) + rng.normal(0, .012, (H, W, 1))
    for n, a in (('tongue-wet', wet), ('tongue-dry', dry)):
        im = Image.fromarray((a.clip(0, 1) * 255).astype('uint8')).filter(ImageFilter.GaussianBlur(1)); [im.save(os.path.join(M, d, n + '.png')) for d in ('', 'lo')]
    Image.fromarray(((1 - crack[..., 0]) * 255).astype('uint8')).filter(ImageFilter.GaussianBlur(2)).save(os.path.join(M, 'tongue-bump.png'))

def foot():
    for lo, vx in ((False, .001), (True, .0018)):
        v, f = bob_mesh(f"""
def toe(a, l) = sphere(1, segs=32, rings=20) | scale(0.0118, 0.021, 0.0105) | move(0, -l, 0) | rot(0, 0, a)
foot = sphere(1, segs=32, rings=20) | scale(0.023, 0.027, 0.0125) | smooth_add(toe(0, 0.031), 0.0035, voxel_size={vx}) | smooth_add(toe(36, 0.028), 0.0035, voxel_size={vx}) | smooth_add(toe(-36, 0.028), 0.0035, voxel_size={vx})
""", 'foot_raw'); v = relax(v, f, 25 if not lo else 9)
        write_obj(os.path.join(M, 'lo' if lo else '', 'foot.obj'), v, v[:, :2] * 0, f); print('foot', len(v))
if __name__ == '__main__':
    os.makedirs(os.path.join(M, 'lo'), exist_ok=True)
    for k in (sys.argv[1:] or ['bodies', 'beak', 'tongue', 'foot']): globals()[k]()
