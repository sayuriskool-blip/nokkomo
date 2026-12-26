"""Passion-fruit nebula: a round star map (centre = where the wide shot looks), azimuthal projection, radius of the picture = RMAX degrees.
python src/make_nebula.py [size]  -> tex/nebula.png + mesh/dome.obj (radius 1, centre direction +Y, inside visible)"""
import sys, zlib, struct, pathlib
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent.parent
N = int(sys.argv[1]) if len(sys.argv) > 1 else 2048
RMAX = 100.0
rng = np.random.default_rng(9)
def noise(x, y, seed, per=64):
    g = np.random.default_rng(seed).random((per, per)).astype(np.float32)
    xi, yi = np.floor(x).astype(int), np.floor(y).astype(int); fx, fy = x - xi, y - yi
    fx, fy = fx*fx*fx*(fx*(fx*6-15)+10), fy*fy*fy*(fy*(fy*6-15)+10)
    a, b, c, d = g[yi % per, xi % per], g[yi % per, (xi+1) % per], g[(yi+1) % per, xi % per], g[(yi+1) % per, (xi+1) % per]
    return (a*(1-fx)+b*fx)*(1-fy) + (c*(1-fx)+d*fx)*fy
def fbm(x, y, seed, o=6):
    s = np.zeros_like(x); a = .5
    for k in range(o): s += a*noise(x, y, seed+k); x, y, a = x*2.03+7.1, y*2.03+3.7, a*.5
    return s
def smooth(a, b, x): t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)
ZOOM = 1.9                                                          # finer pattern: more swirl and more, smaller seeds
u = ((np.arange(N)+.5)/N*2-1)*ZOOM
X, Y = np.meshgrid(u, -u); X = X.astype(np.float32); Y = Y.astype(np.float32)     # Y up
R = np.hypot(X, Y)+1e-6; deg = R*RMAX; A = np.arctan2(Y, X)
# spiral space: unwinding the angle by log r makes the noise stream along the arms
tw = A + 1.55*np.log(R+.05)
cx, cy = np.cos(tw), np.sin(tw); lr = np.log(R+.05)
wx = fbm(X*5+10, Y*5+10, 1, 5)-.5; wy = fbm(X*5+40, Y*5+20, 11, 5)-.5
f1 = fbm(cx*3.2+10+wx*2.0, cy*3.2+lr*3.0+30+wy*2.0, 21, 7)
f2 = fbm(cx*6+20+wx*3, cy*6+lr*6+60+wy*3, 41, 7)
rid = 1-np.abs(2*f2-1)
arm = .5+.5*np.cos(2*(tw)+.6+wx*2.2)                       # two arms
arm2 = .5+.5*np.cos(3*(tw)+2.2+wy*2.4)
fall = smooth(6, 20, deg)*(1-smooth(110, 185, deg)*.75)
gold = np.clip(arm**2.0*(f1*1.9-.38), 0, 1.3)*fall*(.45+.95*rid**2)
mag = np.clip(arm2**1.3*(f1*1.7-.25)+.35*(f2-.35), 0, 1)*(.55+.45*smooth(3, 15, deg))
C = lambda h: np.array([int(h[i:i+2], 16)/255 for i in (0, 2, 4)], np.float32)**2.2
base = C('16062e')[None, None]*(1.0+.9*(f1[..., None]-.4)) + C('3a0f63')[None, None]*(np.exp(-(deg/40)**2)*.8)[..., None]
img = base + mag[..., None]*C('a3259c')*.62 + (mag**3)[..., None]*C('ff5fb0')*.35
img = img*(1-np.clip(gold, 0, 1)[..., None]*.55) + gold[..., None]*C('ff9d1c')*1.05 + (np.clip(gold-.45, 0, 1)**1.5)[..., None]*C('fff0b8')*1.6
# teal-blue breath far out, so the purple has a neighbour
img += (smooth(50, 140, deg)*np.clip(f2-.45, 0, 1))[..., None]*C('2f6bd0')*.5
# pulp: dark seeds sitting in glowing gold sacs, strewn along the gold arms, pointing down the stream
P = np.clip(arm**2.0*(f1*1.9-.38), 0, 1)*fall; placed = []
tries = 0
while len(placed) < 520 and tries < 60000:
    tries += 1
    i, j = rng.integers(0, N, 2)
    if deg[i, j] > 185 or rng.random() > P[i, j]*1.6: continue
    s = rng.uniform(.9, 1.9)*(1+deg[i, j]/110)*N/2/RMAX/ZOOM*1.35                 # half length, px
    if any((i-a)**2+(j-b)**2 < (1.7*(s+c))**2 for a, b, c in placed): continue
    placed.append((i, j, s))
    r = int(s*3.2); y0, y1, x0, x1 = max(0, i-r), min(N, i+r), max(0, j-r), min(N, j+r)
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32); th = A[i, j]+np.pi/2-np.arctan(1/1.55)*-1+rng.uniform(-.3, .3)
    dx, dy = xx-j, -(yy-i); a = dx*np.cos(th)+dy*np.sin(th); b = -dx*np.sin(th)+dy*np.cos(th)
    wid = .52*(1-.38*a/s)                                       # teardrop
    d = np.sqrt((a/s)**2+(b/(s*np.clip(wid, .15, 1)))**2)
    sac = np.exp(-np.clip(d-.95, 0, None)**2/.55); body = 1-smooth(.88, 1.04, d)
    sub = img[y0:y1, x0:x1]
    sub += (sac*.75)[..., None]*C('ffb52e')*1.1
    sub[:] = sub*(1-body[..., None]) + body[..., None]*(C('1b0a1c')*1.0)
    hl = np.exp(-(((a+s*.25)/(s*.28))**2+((b-s*.2)/(s*.11))**2))
    sub += hl[..., None]*C('ffe9b0')*.8
# small painted stars
for k in range(2600):
    i, j = rng.integers(2, N-3, 2); v = rng.random()**5*1.6+.12; c = C('ffe9c0') if rng.random() < .6 else C('e3c8ff')
    img[i, j] += c*v; 
    if v > .7: img[i-1:i+2, j] += c*v*.4; img[i, j-1:j+2] += c*v*.4
out = (np.clip(img, 0, 1)**(1/2.2)*255+.5).astype(np.uint8)
raw = b''.join(b'\0'+out[r].tobytes() for r in range(N))
ck = lambda t, d: struct.pack('>I', len(d))+t+d+struct.pack('>I', zlib.crc32(t+d))
open(HERE/'tex'/'nebula.png', 'wb').write(b'\x89PNG\r\n\x1a\n'+ck(b'IHDR', struct.pack('>IIBBBBB', N, N, 8, 2, 0, 0, 0))+ck(b'IDAT', zlib.compress(raw, 6))+ck(b'IEND', b''))
# dome mesh: centre direction +Y, picture up = +Z
with open(HERE/'mesh'/'dome.obj', 'w') as f:
    nr, na = 24, 64; V = [(0, 1, 0)]; T = [(.5, .5)]; F = []
    for r in range(1, nr+1):
        th = np.radians(RMAX*r/nr)
        for a in range(na):
            p = 2*np.pi*a/na; V.append((np.sin(th)*np.cos(p), np.cos(th), np.sin(th)*np.sin(p))); T.append((.5+.5*r/nr*np.cos(p), .5+.5*r/nr*np.sin(p)))
    idx = lambda r, a: 1+(r-1)*na+a % na
    for a in range(na): F.append((1, idx(1, a+1)+1, idx(1, a)+1))
    for r in range(1, nr):
        for a in range(na): q = [idx(r, a)+1, idx(r, a+1)+1, idx(r+1, a+1)+1, idx(r+1, a)+1]; F += [(q[0], q[1], q[2]), (q[0], q[2], q[3])]
    for v in V: f.write('v %.6f %.6f %.6f\n' % tuple(v))
    for t in T: f.write('vt %.6f %.6f\n' % t)
    for t in F: f.write('f ' + ' '.join(f'{i}/{i}' for i in reversed(t)) + '\n')
print('nebula', N, len(placed), 'seeds')
