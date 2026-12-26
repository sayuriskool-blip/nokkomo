"""Turns the three clean passes into inked 3D: two-tone light, dot shading and the kit's thick black outline."""
import os, sys
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage as nd
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); R = os.path.join(D, 'renders')
L = lambda n: np.asarray(Image.open(os.path.join(D, 'build', n + '.png')).convert('RGB')).astype(float) / 255
ids, col, light = L('4b-ids'), L('4c-colour'), L('4a-light').mean(2)
H, W = light.shape; k = W / 540
code = (ids > .5) @ np.array([1, 2, 4]); inside = code > 0
light = nd.gaussian_filter(light, .8 * k)
step = lambda x, a, w: np.clip((x - a) / w + .5, 0, 1)
lit, core = step(light, .47, .035), step(light, .31, .035)
y, x = np.mgrid[0:H, 0:W]; p = 6.2 * k; u, v = (x + y) / 1.414 / p, (x - y) / 1.414 / p
dots = np.hypot(u - np.round(u), v - np.round(v))
half = step(.40 - dots, 0, .12) * (1 - lit)                          # comic dots in the shadow
tone = (1 - (1 - lit) * .13 - (1 - core) * .12 - half * .10)[..., None]
cool = np.array([.90, .95, 1.06]); shade = (1 - lit)[..., None]
dark = (col.max(2) < .30)[..., None]
img = np.where(dark, col + lit[..., None] * np.array([.055, .065, .085]) + (step(light, .66, .03)[..., None]) * .07, col * tone * (1 - shade * (1 - cool)))
# background: brand blue with polka-dot bubbles, and a ground shadow
bg = np.ones((H, W, 3)) * np.array([146, 198, 226]) / 255
q = 62 * k; bu, bv = x / q, y / q + .5 * (np.round(x / q) % 2); rr = np.hypot(bu - np.round(bu), bv - np.round(bv))
bg += step(.17 - rr, 0, .02)[..., None] * .045
fy = np.where(inside.any(1))[0].max() - 13 * k
g = step(1 - np.hypot((x - W * .5) / (150 * k), (y - fy) / (17 * k)), 0, .02)[..., None]; bg = bg * (1 - g * .27)
# outlines: thick outside, thinner between parts
pad = nd.binary_dilation(inside, nd.generate_binary_structure(2, 1), 1)
outer = step(4.6 * k - nd.distance_transform_edt(~inside), 0, 1.5) * (~inside)
e = np.zeros_like(inside)
for dy, dx in ((0, 1), (1, 0)): e |= (code != np.roll(code, (dy, dx), (0, 1))) & inside & np.roll(inside, (dy, dx), (0, 1))
e = nd.binary_opening(nd.binary_dilation(e, iterations=1), iterations=1) | e
lab, n = nd.label(nd.binary_dilation(e, iterations=int(k)))
size = nd.sum(e, lab, range(1, n + 1)); keep = np.isin(lab, 1 + np.where(size > 14 * k)[0]) & e
inner = step(1.7 * k - nd.distance_transform_edt(~keep), 0, 1.5) * inside
img = np.where(inside[..., None], img, bg)
line = np.maximum(outer, inner)[..., None]
img = img * (1 - line) + line * np.array([.03, .03, .04])
Image.fromarray((img.clip(0, 1) * 255).astype('uint8')).save(os.path.join(R, '4-ink-comic-3d.png')); print('inked', W, H)
