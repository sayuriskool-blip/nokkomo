"""Everything flat for video 6: page layout, panel meshes with UVs, voronoi pieces (bubble, frame, cracked earth), printed backdrops, lettering outlines.
Writes src/layout.pipe (lists for the scene), layout.json (times for the sound), mesh/*.obj, tex/bg-*.png"""
import json, math, os, random, subprocess, glob, pathlib
import numpy as np
from PIL import Image
from scipy import ndimage as nd
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(H)
os.makedirs('mesh', exist_ok=True); os.makedirs('tex', exist_ok=True)
rnd = random.Random(6)
f = lambda v: '%.5g' % v
pts = lambda P: '[' + ','.join('(%s,%s)' % (f(x), f(y)) for x, y in P) + ']'
ROOT = H.replace('\\', '/')

# ---------------------------------------------------------------- small geometry
def clip(P, a, b, c):                       # keep a*x+b*y <= c
    out = []
    for i in range(len(P)):
        p, q = P[i], P[(i + 1) % len(P)]; dp, dq = a*p[0] + b*p[1] - c, a*q[0] + b*q[1] - c
        if dp <= 0: out.append(p)
        if dp * dq < 0: t = dp / (dp - dq); out.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
    return out
def inset(P, d):                            # convex, counter-clockwise
    out = list(P)
    for i in range(len(P)):
        (x0, y0), (x1, y1) = P[i], P[(i + 1) % len(P)]; l = math.hypot(x1 - x0, y1 - y0); nx, ny = (y1 - y0) / l, -(x1 - x0) / l
        out = clip(out, nx, ny, nx * x0 + ny * y0 - d)
    return out
def area(P): return sum(P[i][0] * P[(i+1) % len(P)][1] - P[(i+1) % len(P)][0] * P[i][1] for i in range(len(P))) / 2
def cen(P): return (sum(p[0] for p in P) / len(P), sum(p[1] for p in P) / len(P))
def voronoi(seeds, border):
    cells = []
    for i, (x, y) in enumerate(seeds):
        P = list(border)
        for j, (u, v) in enumerate(seeds):
            if i == j: continue
            a, b = u - x, v - y; P = clip(P, a, b, (u*u + v*v - x*x - y*y) / 2)
            if len(P) < 3: break
        if len(P) >= 3 and area(P) > 1e-7: cells.append(P)
    return cells
def obj(path, V, F, UV=None):
    with open(path, 'w') as o:
        for v in V: o.write('v %.6f %.6f %.6f\n' % tuple(v))
        if UV: [o.write('vt %.6f %.6f\n' % tuple(t)) for t in UV]
        for q in F: o.write('f ' + ' '.join(('%d/%d' % (k+1, k+1)) if UV else str(k+1) for k in q) + '\n')

# unit picture card, faces -Y
obj('mesh/quad.obj', [(-.5,0,-.5),(.5,0,-.5),(.5,0,.5),(-.5,0,.5)], [(0,1,2),(0,2,3)], [(0,0),(1,0),(1,1),(0,1)])

# ---------------------------------------------------------------- the page (metres; Noki in the centre panel is life size, its floor is z = 0)
X0, X1 = -.415, .415; ZP = .638                                   # page edges; top of the centre panel
GR, GS = .015, .0082                                              # white frame around big rooms / small panels
rect = lambda x0, z0, x1, z1: [(x0,z0),(x1,z0),(x1,z1),(x0,z1)]
panels = []                                                       # name, outer polygon, frame, ring level, palette
ZL, ZR = .322, .304
panels += [('P3', rect(-.233,-.018,.233,ZP), .018, 0), ('P1', rect(X0,ZL,-.233,ZP), GR, 1), ('R5', rect(.233,ZR,X1,ZP), GR, 1), ('P2', rect(.233,-.018,X1,ZR), GR, 1), ('R4', rect(X0,-.018,-.233,ZL), GR, 1),
           ('TT', [(X0,ZP),(X1,ZP),(X1,.921),(X0,.937)], .0105, 2)]
# rows of small panels: (name, z at left/right of the lower edge, of the upper edge, share of widths, slant)
rows = [('T2', (.937,.921), (1.037,1.053), [1.15,.85,1.1,.8,1.1], 3), ('B1', (-.150,-.134), (-.018,-.018), [.95,1.15,.8,1.15,.95], 3),
        ('T1', (1.037,1.053), (1.137,1.137), [.9,1.1,.8,1.05,.85,1.0], 4), ('B2', (-.250,-.262), (-.150,-.134), [1.05,.85,1.1,.8,1.05,.9], 4),
        ('B3', (-.345,-.345), (-.250,-.262), [.9,1.05,.8,1.0,.8,1.05,.9], 5)]
for nm, lo, hi, sh, lev in rows:
    s = sum(sh); xs = [X0]; sl = [0]
    for k, w in enumerate(sh): xs.append(xs[-1] + w / s * (X1 - X0)); sl.append(0 if k == len(sh) - 1 else (.013 if (k + lev) % 2 else -.013) * rnd.uniform(.7, 1.15))
    z = lambda e, x: e[0] + (e[1] - e[0]) * (x - X0) / (X1 - X0)
    for k in range(len(sh)):
        a, b, sa, sb = xs[k], xs[k+1], sl[k], sl[k+1]
        panels.append((f'{nm}{k}', [(a-sa, z(lo, a-sa)), (b-sb, z(lo, b-sb)), (b+sb, z(hi, b+sb)), (a+sa, z(hi, a+sa))], GS, lev))
# when each panel lands: thuds of the big ones, then two arms of a spiral
TL = {'P3': 6.30, 'P1': 6.66, 'P2': 6.75, 'R5': 6.84, 'R4': 6.93, 'TT': 7.06}
for k in range(5): TL[f'T2{k}'] = 7.13 + .07*k; TL[f'B1{4-k}'] = 7.165 + .07*k
for k in range(6): TL[f'T1{k}'] = 7.47 + .06*k; TL[f'B2{5-k}'] = 7.50 + .06*k
for k in range(7): TL[f'B3{k}'] = 7.82 + .055*k
names, cx, cz, hw, hh, rings, inn, tl, lev, info = [], [], [], [], [], [], [], [], [], []
for nm, P, d, L in panels:
    q = inset(P, d); xs = [p[0] for p in P]; zs = [p[1] for p in P]; c = ((min(xs)+max(xs))/2, (min(zs)+max(zs))/2)
    P = [(x-c[0], y-c[1]) for x, y in P]; q = [(x-c[0], y-c[1]) for x, y in q]
    names.append(nm); cx.append(c[0]); cz.append(c[1]); rings.append(P); inn.append(q); tl.append(TL[nm]); lev.append(L)
    w = max(abs(x) for x, _ in q) + .002; h = max(abs(y) for _, y in q) + .002; hw.append(w); hh.append(h)
    e = [(x * 1.0, y * 1.0) for x, y in inset(P, d * .55)]        # the picture card reaches a little under the frame
    ww, hh_ = max(abs(x) for x, _ in e), max(abs(y) for _, y in e)
    obj(f'mesh/pic_{nm}.obj', [(x, 0, y) for x, y in e], [(0, k, k+1) for k in range(1, len(e)-1)], [(.5 + x/2/ww, .5 + y/2/hh_) for x, y in e])
    info.append(dict(name=nm, aspect=ww/hh_, w=2*ww, h=2*hh_, level=L, land=TL[nm], x=c[0], z=c[1]))

# ---------------------------------------------------------------- frame of panel 3 in pieces (page coordinates, centre of the panel = 0)
P = rings[0]; q = inn[0]; border = []
def along(A, B, n):
    ts = [0] + sorted((k + rnd.uniform(-.25, .25)) / n for k in range(1, n)) + [1]; return [((A[0]+(B[0]-A[0])*t, A[1]+(B[1]-A[1])*t), t) for t in ts]
shards = []
for k in range(4):
    A, B, a, b = P[k], P[(k+1) % 4], q[k], q[(k+1) % 4]; n = 4 if k % 2 == 0 else 6
    O = along(A, B, n); jag = [0] + [rnd.uniform(-.035, .035) for _ in range(n-1)] + [0]
    for m in range(n):
        t0, t1 = O[m][1], O[m+1][1]; i0, i1 = t0 + jag[m], t1 + jag[m+1]; L = lambda U, V, t: (U[0]+(V[0]-U[0])*t, U[1]+(V[1]-U[1])*t)
        S = [L(A,B,t0), L(A,B,t1), L(a,b,min(1,max(0,i1))), L(a,b,min(1,max(0,i0)))]; c = cen(S); shards.append((c[0], c[1], [(x-c[0], y-c[1]) for x, y in S]))
# ---------------------------------------------------------------- speech bubble 3 in pieces: ellipse 1 x .74 (half axes) and its tail
E = [(math.cos(2*math.pi*k/36), .74*math.sin(2*math.pi*k/36)) for k in range(36)]
seeds = []
while len(seeds) < 46:
    p = (rnd.uniform(-1, 1), rnd.uniform(-.74, .74))
    if (p[0])**2 + (p[1]/.74)**2 < 1.05 and all(math.hypot(p[0]-s[0], p[1]-s[1]) > .16 for s in seeds): seeds.append(p)
bub = [(cen(c)[0], cen(c)[1], [(x-cen(c)[0], y-cen(c)[1]) for x, y in c]) for c in voronoi(seeds, E)]
# cracks: the longest chain of cell borders from the top rim downwards, as thin wedges
def crack(x, y, a, n, w):
    L, R = [], []
    for k in range(n + 1):
        ww = w * (1 - k / n) + .002; L.append((x + ww*math.cos(a+1.57), y + ww*math.sin(a+1.57))); R.append((x - ww*math.cos(a+1.57), y - ww*math.sin(a+1.57)))
        s = rnd.uniform(.11, .19); a += rnd.choice([-1, 1]) * rnd.uniform(.35, .8); x += s*math.cos(a); y += s*math.sin(a)
        a0 = a
    return L + R[::-1]
cracks = [crack(-.25, .74*.97, -1.45, 7, .030), crack(.55, .74*.83, -2.2, 5, .024), crack(.93, -.1, -3.0, 4, .024), crack(-.1, .2, -.5, 5, .018), crack(-.9, .1, -.2, 4, .02)]
# ---------------------------------------------------------------- cracked earth: plates with gaps, one mesh, 1.6 x 1.7, top at z = 0 (small near Noki)
seeds = []
tries = 0
while tries < 9000:
    tries += 1; p = (rnd.uniform(-1.05, 1.05), rnd.uniform(-.75, 1.25)); r = .062 + .055 * math.hypot(p[0], p[1])
    if all(math.hypot(p[0]-s[0], p[1]-s[1]) > r for s in seeds): seeds.append(p)
V, F, plates = [], [], []
for c in voronoi(seeds, rect(-1.05, -.75, 1.05, 1.25)):
    r = .062 + .055*math.hypot(*cen(c)); g = inset(c, .0035 + .02 * r)
    if len(g) < 3: continue
    dz = rnd.uniform(-.004, .003); tx, ty = rnd.uniform(-.05, .05), rnd.uniform(-.05, .05); m = cen(g); n = len(g); b = len(V)
    V += [(x, y, dz + (x-m[0])*tx + (y-m[1])*ty) for x, y in g] + [(x, y, -.03) for x, y in g]
    F += [tuple(b + k for k in range(n))] + [(b+k, b+n+k, b+n+(k+1) % n, b+(k+1) % n) for k in range(n)]
F3 = []
for q_ in F: F3 += [(q_[0], q_[k], q_[k+1]) for k in range(1, len(q_)-1)]
obj('mesh/earth.obj', V, F3)
# ---------------------------------------------------------------- half a stage curtain, x 0..1 (hangs from x=0), z 0..1, folds towards -Y
nx, nz = 72, 10; V, F = [], []
for j in range(nz + 1):
    for i in range(nx + 1):
        x, z = i/nx, j/nz; d = .5 + .5*math.sin(2*math.pi*7*x + .5*math.sin(3*z)); V.append((x, -.1*d*(1 - .25*z), z - .012*math.cos(2*math.pi*7*x)*(1-z)))
for j in range(nz):
    for i in range(nx): a = j*(nx+1)+i; F += [(a, a+1, a+nx+2), (a, a+nx+2, a+nx+1)]
obj('mesh/curtain.obj', V, F)

# ---------------------------------------------------------------- lettering: outline of a word in Luckiest Guy (one size: 1 = height of a capital)
def word(text, out):
    exe = sorted(glob.glob(os.path.expanduser('~/.cache/hyperframes/chrome/**/chrome-headless-shell.exe'), recursive=True))[-1]
    font = pathlib.Path('C:/Users/PC/OneDrive/Nokkomo/videos/noki-shorts/_shared/fonts/luckiest-guy-latin-400-normal.woff2').as_uri()
    os.makedirs('work/w', exist_ok=True); p = os.path.abspath('work/w/w.html')
    open(p, 'w').write(f'<style>@font-face{{font-family:L;src:url("{font}")}}body{{margin:0;background:#fff}}div{{font:400 300px/400px L;padding:40px 40px;white-space:nowrap;letter-spacing:10px}}</style><div>{text}</div>')
    subprocess.run([exe, '--disable-gpu', '--hide-scrollbars', '--allow-file-access-from-files', f'--user-data-dir={os.path.abspath("work/w/u")}', '--window-size=1600,480', '--virtual-time-budget=2000', f'--screenshot={os.path.abspath(out)}', pathlib.Path(p).as_uri()], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    im = 1 - np.asarray(Image.open(out).convert('L')).astype(float) / 255; lab, m = nd.label(im > .5); ys, xs = np.nonzero(im > .5); h = ys.max() - ys.min(); mx, my = (xs.max() + xs.min()) / 2, (ys.max() + ys.min()) / 2
    res = []
    for k in range(1, m + 1):
        a = np.pad(np.where(nd.binary_dilation(lab == k, iterations=2), im, 0), 1); loops = [[((x - 1 - mx) / h, -(y - 1 - my) / h) for x, y in simp(l, 1.1)] for l in trace(a > .5)]
        res.append(sorted(loops, key=lambda l: -abs(area(l))))
    return res
def trace(b):                               # boundary loops along pixel edges
    nxt = {}
    Hh, W = b.shape
    for y, x in zip(*np.nonzero(b)):
        if not b[y-1, x]: nxt.setdefault((x, y), []).append((x+1, y))
        if not b[y, x+1]: nxt.setdefault((x+1, y), []).append((x+1, y+1))
        if not b[y+1, x]: nxt.setdefault((x+1, y+1), []).append((x, y+1))
        if not b[y, x-1]: nxt.setdefault((x, y+1), []).append((x, y))
    out = []
    while nxt:
        s = next(iter(nxt)); l = [s]; c = s
        while True:
            n = nxt[c].pop();
            if not nxt[c]: del nxt[c]
            if n == s: break
            l.append(n); c = n
        if len(l) > 40: out.append(l)
    return out
def simp(l, e):                             # smooth the pixel stairs, then Douglas-Peucker
    a = np.array(l, float); a = nd.uniform_filter1d(a, 7, axis=0, mode='wrap'); i = int(np.argmax(((a - a[0])**2).sum(1)))
    def dp(p):
        if len(p) < 3: return [p[0]]
        d = p[-1] - p[0]; L = math.hypot(*d) or 1e-9; k = np.abs((p[:, 0]-p[0, 0])*d[1] - (p[:, 1]-p[0, 1])*d[0]) / L; j = int(k.argmax())
        return dp(p[:j+1]) + dp(p[j:]) if k[j] > e else [p[0]]
    return [tuple(x) for x in dp(a[:i+1]) + dp(np.vstack([a[i:], a[:1]]))]
gasp = word('GASP!', 'work/w/gasp.png'); bang = word('!!', 'work/w/bang.png'); q1 = word('?', 'work/w/q.png')
wl = lambda W: '[' + ','.join('[' + ','.join(pts(l) for l in L) + ']' for L in W) + ']'

with open('src/layout.pipe', 'w') as o:
    o.write('# made by assets.py\n_R = "%s/"\n' % ROOT)
    o.write('pn_ = [%s]\n' % ','.join('"%s"' % n for n in names))
    for k, v in (('px_', cx), ('pz_', cz), ('pw_', hw), ('ph_', hh), ('pt_', tl), ('pl_', lev)): o.write('%s = [%s]\n' % (k, ','.join(f(x) for x in v)))
    o.write('po_ = [%s]\npi_ = [%s]\n' % (','.join(map(pts, rings)), ','.join(map(pts, inn))))
    o.write('shard_ = [%s]\n' % ','.join('(%s,%s,%s)' % (f(a), f(b), pts(p)) for a, b, p in shards))
    o.write('bub_ = [%s]\n' % ','.join('(%s,%s,%s)' % (f(a), f(b), pts(p)) for a, b, p in bub))
    o.write('crack_ = [%s]\n' % ','.join(map(pts, cracks)))
    o.write('w_gasp = %s\nw_bang = %s\nw_q = %s\n' % (wl(gasp), wl(bang), wl(q1)))
json.dump(info, open('layout.json', 'w'), indent=1)
print(len(names), 'panels,', len(shards), 'frame pieces,', len(bub), 'bubble pieces, letters', len(gasp))
n = 48; obj('mesh/disc.obj', [(math.cos(2*math.pi*k/n), 0, math.sin(2*math.pi*k/n)) for k in range(n)], [(0, k, k+1) for k in range(1, n-1)], [(.5 + .5*math.cos(2*math.pi*k/n), .5 + .5*math.sin(2*math.pi*k/n)) for k in range(n)])
