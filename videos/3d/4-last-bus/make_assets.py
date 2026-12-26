"""Textures and small UV meshes for the street (own work, no outside pictures). Run with noki-3d-looks/src/.venv python."""
import os, numpy as np
from PIL import Image, ImageDraw, ImageFilter
O = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'assets') + '/'
R = np.random.default_rng(7)

# --- four rooms seen through a window (warm light, curtains, a lamp, a plant): emissive picture on each pane
def room(k):
    W, H = 256, 384; y, x = np.mgrid[0:H, 0:W] / np.array([H, W])[:, None, None]
    lx, ly = [(.62, .30), (.35, .22), (.5, .36), (.7, .25)][k]
    g = np.exp(-(((x - lx) / .42) ** 2 + ((y - ly) / .5) ** 2))
    a = np.array([.60, .27, .09]); b = np.array([1.0, .80, .44]); im = a + (b - a) * g[..., None]
    im = Image.fromarray((np.clip(im, 0, 1) * 255).astype('uint8')); d = ImageDraw.Draw(im)
    dk, md = (118, 52, 24), (150, 72, 30)
    if k == 0:   # hanging lamp + table plant
        d.line([(lx*W, 0), (lx*W, 78)], fill=dk, width=4); d.polygon([(lx*W-34, 116), (lx*W+34, 116), (lx*W+14, 78), (lx*W-14, 78)], fill=(255, 226, 150))
        d.rectangle([0, 318, W, 330], fill=dk); d.rectangle([52, 276, 88, 318], fill=md)
        for a_ in (-50, -25, 0, 25, 50): d.line([(70, 278), (70 + 60*np.sin(np.radians(a_)), 278 - 70*np.cos(np.radians(a_)))], fill=dk, width=9)
    if k == 1:   # bookshelf
        for r in range(3):
            d.rectangle([110, 150 + r*78, 246, 158 + r*78], fill=dk); xx = 116
            while xx < 236: w = int(R.integers(9, 18)); h = int(R.integers(38, 60)); d.rectangle([xx, 150 + r*78 - h, xx + w - 2, 150 + r*78], fill=[dk, md, (176, 80, 40), (120, 92, 40)][int(R.integers(4))]); xx += w
    if k == 2:   # picture and armchair
        d.rectangle([54, 100, 130, 170], outline=dk, width=8); d.rounded_rectangle([120, 236, 240, 384], 34, fill=md); d.rounded_rectangle([104, 290, 256, 384], 24, fill=dk)
    if k == 3:   # window plant row + pendant
        d.line([(lx*W, 0), (lx*W, 60)], fill=dk, width=4); d.ellipse([lx*W-30, 56, lx*W+30, 116], fill=(255, 232, 170))
        for q in (46, 112, 178): d.rectangle([q, 330, q + 38, 372], fill=dk); d.ellipse([q - 12, 268, q + 50, 340], fill=md)
    # curtains
    c = Image.new('L', (W, H), 0); e = ImageDraw.Draw(c); s = [46, 30, 58, 36][k]
    e.polygon([(0, 0), (s + 26, 0), (s, 190), (s - 14, H), (0, H)], fill=255); e.polygon([(W, 0), (W - s - 26, 0), (W - s, 190), (W - s + 14, H), (W, H)], fill=255)
    cu = np.array([[214, 120, 62], [226, 146, 84], [200, 96, 66], [222, 150, 70]][k]) * (.80 + .20*np.sin(np.arange(W) * .42))[None, :, None] * np.ones((H, 1, 1))
    im = Image.composite(Image.fromarray(np.clip(cu, 0, 255).astype('uint8')), im, c).filter(ImageFilter.GaussianBlur(2.2)); return im
for k in range(4): room(k).save(O + f'win{k}.png')
# a pane 1 wide (y) x 1 high (z), readable from +x and from -x
with open(O + 'pane.obj', 'w') as f:
    f.write('v .5 -.5 -.5\nv .5 .5 -.5\nv .5 .5 .5\nv .5 -.5 .5\nv -.5 .5 -.5\nv -.5 -.5 -.5\nv -.5 -.5 .5\nv -.5 .5 .5\nvt 0 0\nvt 1 0\nvt 1 1\nvt 0 1\nf 1/1 2/2 3/3 4/4\nf 5/1 6/2 7/3 8/4\n')

# --- cracked earth: voronoi plates, colour + height, tiles
N, M = 1024, 70; pts = R.random((M, 2)); yy, xx = np.mgrid[0:N, 0:N] / N
wob = lambda s: sum(np.sin(2*np.pi*(xx*R.integers(1, 7) + yy*R.integers(1, 7)) + R.random()*6.3) for _ in range(6)) * s
X, Y = xx + wob(.0035), yy + wob(.0035); d1 = np.full((N, N), 9.); d2 = d1.copy(); idx = np.zeros((N, N), int)
for i, (a, b) in enumerate(pts):
    dx = np.abs(X - a) % 1; dy = np.abs(Y - b) % 1; d = np.hypot(np.minimum(dx, 1-dx), np.minimum(dy, 1-dy))
    m = d < d1; d2 = np.where(m, d1, np.minimum(d2, d)); idx[m] = i; d1 = np.where(m, d, d1)
e = np.clip((d2 - d1) / .020, 0, 1); e = e*e*(3 - 2*e); tone = R.random(M)[idx]
gr = np.asarray(Image.fromarray((R.random((N, N))*255).astype('uint8')).filter(ImageFilter.GaussianBlur(1.6))) / 255. - .5
c = np.array([.86, .60, .35]) * (.90 + .16*tone[..., None] + .5*gr[..., None]); c = c*e[..., None] + np.array([.24, .12, .06])*(1 - e[..., None])
Image.fromarray((np.clip(c, 0, 1)*255).astype('uint8')).save(O + 'crack.png')
Image.fromarray((np.clip(e*.85 + .1*tone*e + gr*.2, 0, 1)*255).astype('uint8')).save(O + 'crack_h.png')

# --- cheek: a half ball with planar UVs and Noki's own white and blush, for the big breath
im = np.ones((256, 256, 3)) * np.array([244, 243, 240]) / 255; y, x = np.mgrid[0:256, 0:256] / 255 - .5
g = np.clip(np.exp(-((x/.20)**2 + (y/.15)**2)) * 1.0, 0, 1)[..., None]; im = im*(1 - g) + np.array([.97, .60, .72])*g
Image.fromarray((im*255).astype('uint8')).save(O + 'cheek.png')
S, Q = 40, 14
with open(O + 'cheek.obj', 'w') as f:      # points along -y, radius 1
    P = [(np.sin(q/Q*np.pi*.62)*np.cos(s/S*2*np.pi), -np.cos(q/Q*np.pi*.62), np.sin(q/Q*np.pi*.62)*np.sin(s/S*2*np.pi)) for q in range(Q+1) for s in range(S)]
    for p in P: f.write('v %.5f %.5f %.5f\n' % p)
    for p in P: f.write('vt %.5f %.5f\n' % (.5 + .45*p[0], .5 + .45*p[2]))
    for q in range(Q):
        for s in range(S):
            a, b, c_, d = q*S+s+1, q*S+(s+1) % S+1, (q+1)*S+(s+1) % S+1, (q+1)*S+s+1; f.write(f'f {d}/{d} {c_}/{c_} {b}/{b} {a}/{a}\n')
print('ok')
