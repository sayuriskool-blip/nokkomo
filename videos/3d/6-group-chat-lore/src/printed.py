"""Printed comic backdrops, drawn flat with numpy: sunbursts, halftone, speed lines, stripes."""
import numpy as np
from PIL import Image
C = lambda h: np.array([int(h[i:i+2], 16) for i in (1, 3, 5)]) / 255.
sm = lambda x, w: np.clip(x / w + .5, 0, 1)
def grid(w, h, cx=.5, cy=.5):               # x to the right, y up, 1 = half the longer side
    y, x = np.mgrid[0:h, 0:w]; m = max(w, h) / 2
    return (x + .5 - w * cx) / m, -(y + .5 - h * cy) / m, 1 / m
def mix(a, b, m): return a * (1 - m[..., None]) + b * m[..., None]
def flat(w, h, c): return np.ones((h, w, 3)) * C(c)
def burst(w, h, c1, c2, n=14, ph=0., cx=.5, cy=.5, twist=0.):
    x, y, p = grid(w, h, cx, cy); r = np.hypot(x, y) + 1e-6; a = np.arctan2(y, x) + ph + twist * r; s = np.sin(a * n); return mix(flat(w, h, c1), C(c2), sm(s * r / n, p * 1.2))
def dots(img, c, amount, pitch=.05, ang=.7854):   # amount(x, y, r) 0..1: size of the dots
    h, w = img.shape[:2]; x, y, p = grid(w, h); u = (x*np.cos(ang) + y*np.sin(ang)) / pitch; v = (-x*np.sin(ang) + y*np.cos(ang)) / pitch
    d = np.hypot(u - np.round(u), v - np.round(v)); a = np.clip(amount(x, y, np.hypot(x, y)), 0, 1); return mix(img, C(c), sm((a * .72 - d) * pitch, p * 1.2) * (a > .02))
def lines(img, c, ph=0., n=60, r0=.55, cx=.5, cy=.5, seed=1, w=.35):   # radial speed lines from the rim inwards
    h, w_ = img.shape[:2]; x, y, p = grid(w_, h, cx, cy); r = np.hypot(x, y); a = (np.arctan2(y, x) / 2 / np.pi) % 1 * n; k = np.floor(a).astype(int) % n; R = np.random.default_rng(seed); st = r0 + R.uniform(0, .45, n)[(k + int(ph)) % n]
    d = np.abs(a - np.floor(a) - .5) * 2 * np.pi * r / n; wd = np.clip(r - st, 0, 1) * w * np.pi / n * 2; return mix(img, C(c), sm(wd - d, p * 1.2) * (r > st))
def stripes(w, h, c1, c2, n=6, ph=0., ang=.6):
    x, y, p = grid(w, h); s = (x*np.cos(ang) + y*np.sin(ang)) * n / 2 + ph; return mix(flat(w, h, c1), C(c2), sm((np.abs(s - np.round(s)) - .25) * 2 / n, p * 1.2))
def wind(img, c, ph, n=9, seed=2):           # horizontal speed lines that run to the left
    h, w = img.shape[:2]; x, y, p = grid(w, h); R = np.random.default_rng(seed)
    for k in range(n):
        y0 = R.uniform(-.8, .8); L = R.uniform(.5, 1.1); x0 = 2.2 - ((R.uniform(0, 4) + ph * R.integers(1, 3) * 4) % 4); t = (x - x0) / L; wd = .02 * np.clip(1 - np.abs(t * 2 - 1), 0, 1); img = mix(img, C(c), sm(wd - np.abs(y - y0), p * 1.2) * ((t > 0) & (t < 1)))
    return img
def ring(img, c, r0, wd, cx=.5, cy=.5):
    h, w = img.shape[:2]; x, y, p = grid(w, h, cx, cy); return mix(img, C(c), sm(wd - np.abs(np.hypot(x, y) - r0), p * 1.2))
def save(img, path, ss=1):
    im = Image.fromarray((img.clip(0, 1) * 255 + .5).astype('uint8'));
    if ss > 1: im = im.resize((im.width // ss, im.height // ss), Image.LANCZOS)
    im.save(path)
