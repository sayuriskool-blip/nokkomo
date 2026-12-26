"""Static textures: tileable clay thumbprint bump map (boxed on every prop), ramen/label-free little pictures."""
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
rng = np.random.default_rng(5)
N = 1024                                   # one tile = 0.16 m
def wrapnoise(s, seed):
    r = np.random.default_rng(seed).standard_normal((N, N)); g = gaussian_filter(r, s, mode='wrap'); return g / g.std()
def thumbs(seed, n=26):
    r = np.random.default_rng(seed); h = 0.55 * wrapnoise(34, seed) + 0.30 * wrapnoise(14, seed + 1) + 0.10 * wrapnoise(4, seed + 2)
    Y, X = np.mgrid[0:N, 0:N]
    for _ in range(n):
        cx, cy, a = r.uniform(0, N), r.uniform(0, N), r.uniform(0, np.pi); L, W = r.uniform(62, 92), r.uniform(42, 60)
        dx = (X - cx + N / 2) % N - N / 2; dy = (Y - cy + N / 2) % N - N / 2
        u = dx * np.cos(a) + dy * np.sin(a); v = -dx * np.sin(a) + dy * np.cos(a)
        q = np.sqrt((u / L) ** 2 + (v / W) ** 2); m = np.clip(1 - q, 0, 1); m = m * m * (3 - 2 * m)
        warp = 9 * np.sin(u / 23 + r.uniform(0, 6)) + 5 * np.sin(v / 17)
        h += -1.15 * m + 0.42 * m ** 0.6 * np.sin(2 * np.pi * (np.sqrt(u ** 2 * .55 + v ** 2) + warp * .5) / 10.5)
    for _ in range(9):                     # a few tool scratches
        cx, cy, a = r.uniform(0, N), r.uniform(0, N), r.uniform(0, np.pi); dx = (X - cx + N / 2) % N - N / 2; dy = (Y - cy + N / 2) % N - N / 2
        u = dx * np.cos(a) + dy * np.sin(a); v = -dx * np.sin(a) + dy * np.cos(a) + 6 * np.sin(u / 40)
        h -= 0.7 * np.exp(-(v / 2.6) ** 2) * np.clip(1 - np.abs(u) / 110, 0, 1)
    h = (h - h.mean()) / h.std(); return np.clip(128 + 40 * h, 0, 255).astype(np.uint8)
for k in range(3): Image.fromarray(thumbs(40 + 10 * k)).save(f'tex/thumb{k}.png')
print('ok')
