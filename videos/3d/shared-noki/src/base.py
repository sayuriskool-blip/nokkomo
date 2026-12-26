"""Builds the shared Noki sculpt from the kit's front and side drawings (1 px of noki-front.png = 1 mm).
Writes build/<name>.obj (body with UVs, posed) and build/<name>.png (its painted colours)."""
import subprocess, sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); B = os.path.join(HERE, '..', 'build')
BOB = os.path.expanduser('~/.local/bin/bob.exe')
U0, U1, V0, V1 = -0.17, 0.17, -0.02, 0.66          # metres covered by the texture
NECK = 0.135

def bob_mesh(script, out):
    p = os.path.join(B, out + '.pipe'); open(p, 'w', newline='\n').write(script)
    r = subprocess.run([BOB, 'eval', '--out', os.path.join(B, out + '.obj'), p], capture_output=True, text=True)
    print(r.stdout.strip()[:400], r.stderr.strip()[:400]); r.check_returncode()
    v, f = [], []
    for l in open(os.path.join(B, out + '.obj')):
        if l.startswith('v '): v.append([float(x) for x in l.split()[1:4]])
        elif l.startswith('f '): f.append([int(x.split('/')[0]) - 1 for x in l.split()[1:]])
    return np.array(v), f

def relax(v, f, n=40):
    """Taubin smoothing: takes out the voxel ripple of smooth_add without shrinking the shape."""
    from scipy.sparse import coo_matrix, diags
    i = np.concatenate([[q[k] for k in range(len(q))] for q in f]); j = np.concatenate([[q[(k + 1) % len(q)] for k in range(len(q))] for q in f])
    A = coo_matrix((np.ones(len(i)), (i, j)), shape=(len(v),) * 2).tocsr(); A = ((A + A.T) > 0).astype(float)
    L = diags(1 / np.asarray(A.sum(1)).ravel()) @ A
    for _ in range(n): v = v + .5 * (L @ v - v); v = v - .53 * (L @ v - v)
    return v

def pose(v, roll, yaw):
    """Turns the head on a soft neck."""
    w = np.clip((v[:, 2] - (NECK - 0.03)) / 0.06, 0, 1); w = w * w * (3 - 2 * w)
    a, b = np.radians(roll) * w, np.radians(yaw) * w
    x, y, z = v[:, 0], v[:, 1], v[:, 2] - NECK
    x, z = x * np.cos(a) + z * np.sin(a), -x * np.sin(a) + z * np.cos(a)
    x, y = x * np.cos(b) - y * np.sin(b), x * np.sin(b) + y * np.cos(b)
    return np.stack([x, y, z + NECK], 1)

def write_obj(path, v, uv, f):
    with open(path, 'w', newline='\n') as o:
        o.write(''.join('v %.6f %.6f %.6f\n' % tuple(p) for p in v))
        o.write(''.join('vt %.6f %.6f\n' % tuple(p) for p in uv))
        o.write(''.join('f ' + ' '.join('%d/%d' % (i + 1, i + 1) for i in q) + '\n' for q in f))

def paint(path, black, white, blush, soft=0.0, blush_soft=0.004, belly_tint=None, real=False, sx=1.0, sz=1.0):
    W, H = 2048, 4096; k = W / (U1 - U0)
    def ell(d, cx, cz, rx, rz, c=255):
        cx, rx, cz, rz = cx * sx, rx * sx, cz * sz, rz * sz
        X, Y = (cx - U0) * k, H - (cz - V0) * k * (H / W) / ((V1 - V0) / (U1 - U0))
        d.ellipse([X - rx * k, Y - rz * k, X + rx * k, Y + rz * k], fill=c)
    m = Image.new('L', (W, H), 0); d = ImageDraw.Draw(m)
    for s in (-1, 1): ell(d, s * .0505, .209, .0515, .054)
    ell(d, 0, .168, .090, .046); ell(d, 0, .130, .066, .040); ell(d, 0, .086, .084, .078)
    m = m.filter(ImageFilter.GaussianBlur(22)).point(lambda p: 255 if p > 127 else 0)      # rounds the joints
    m = m.filter(ImageFilter.GaussianBlur(max(1.5, soft * k)))
    img = Image.composite(Image.new('RGB', (W, H), white), Image.new('RGB', (W, H), black), m)
    b = Image.new('L', (W, H), 0); d = ImageDraw.Draw(b)
    for s in (-1, 1): ell(d, s * .073, .180, .0135, .0085)
    b = b.filter(ImageFilter.GaussianBlur(max(1.5, blush_soft * k)))
    img = Image.composite(Image.new('RGB', (W, H), blush), img, b)
    if real:                                          # a warm collar and a cool shade low on the belly
        a = np.asarray(img).astype(float) / 255; mm = np.asarray(m)[..., None] / 255.
        z = V0 + (V1 - V0) * (1 - (np.arange(H) + .5) / H); z = z[:, None, None] / sz
        zz = (z - .142) / np.where(z > .142, .030, .075); g = np.exp(-zz ** 2) * mm * .42      # quick at the throat, long fade down the chest
        a = a * (1 - g) + g * np.array([.98, .78, .42])
        img = Image.fromarray((a * 255).clip(0, 255).astype('uint8'))
    img.save(path)

def foot():
    v, f = bob_mesh("""
def toe(a, l) = sphere(1, segs=32, rings=20) | scale(0.0118, 0.021, 0.0105) | move(0, -l, 0) | rot(0, 0, a)
foot = sphere(1, segs=32, rings=20) | scale(0.023, 0.027, 0.0125) | smooth_add(toe(0, 0.031), 0.0035, voxel_size=0.001) | smooth_add(toe(36, 0.028), 0.0035, voxel_size=0.001) | smooth_add(toe(-36, 0.028), 0.0035, voxel_size=0.001)
""", 'foot_raw'); v = relax(v, f, 25)
    write_obj(os.path.join(B, 'foot.obj'), v, v[:, :2] * 0, f)

def fingerprints(path, seed=2):
    """Bump map of a hand-pressed clay skin: soft mottling and a few thumb prints."""
    rng = np.random.default_rng(seed); W, H = 1024, 2048
    def blur(r): return np.asarray(Image.fromarray((rng.random((H, W)) * 255).astype('uint8')).filter(ImageFilter.GaussianBlur(r))).astype(float)
    g = sum((lambda q: (q - q.mean()) / q.std() * w)(blur(r)) for r, w in ((3, .25), (9, .5), (26, .8))) * 12 + 128
    y, x = np.mgrid[0:H, 0:W].astype(float)
    for _ in range(34):
        cx, cy, a = rng.uniform(150, W - 150), rng.uniform(H * .5, H), rng.uniform(0, 3.14); r = rng.uniform(34, 48)
        X = (x - cx) * np.cos(a) + (y - cy) * np.sin(a); Y = (-(x - cx) * np.sin(a) + (y - cy) * np.cos(a)) * .72
        d = np.hypot(X, Y + 6 * np.sin(X / 16)); e = np.clip(1 - d / r, 0, 1) ** .6
        g += e * (9 * np.sin(d * 1.05) - 22)
    Image.fromarray(g.clip(0, 255).astype('uint8')).save(path)

def body(name, sx=1.0, sz=1.0, hsx=1.0, roll=-5, yaw=8, noise=None, **colours):
    s = f"""
_h = sphere(1, segs=64, rings=40) | scale({.122*hsx*sx}, {.102*hsx*sx}, {.103*hsx*sz}) | move(0, 0, {.212*sz})
_b = sphere(1, segs=64, rings=40) | scale({.104*sx}, {.090*sx}, {.088*sz}) | move(0, 0, {.094*sz})
_t = sphere(1, segs=32, rings=20) | scale(0.026, 0.034, 0.015) | rot(28, 0, 0) | move(0, {.092*sx}, {.045*sz})
body = _h | smooth_add(_b, 0.016, voxel_size=0.0024) | smooth_add(_t, 0.012, voxel_size=0.0024)
"""
    v, f = bob_mesh(s, name + '_raw'); v = relax(v, f)
    uv = np.stack([(v[:, 0] - U0) / (U1 - U0), (v[:, 2] + 3 * np.maximum(0, v[:, 1]) - V0) / (V1 - V0)], 1).clip(0.001, .999)
    paint(os.path.join(B, name + '.png'), sx=sx, sz=sz, **colours)
    if noise: v = noise(v, uv, os.path.join(B, name + '.png'))
    write_obj(os.path.join(B, name + '.obj'), pose(v, roll, yaw), uv, f)
    print(name, len(v), 'verts', v.min(0).round(3), v.max(0).round(3))
if __name__ == '__main__':
    body('kit', black=(34, 34, 37), white=(246, 246, 246), blush=(247, 160, 172))

