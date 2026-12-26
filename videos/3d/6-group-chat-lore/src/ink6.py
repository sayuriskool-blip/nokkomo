"""Comic 3D for a whole sequence: ids + colour + light passes -> inked frames. No flicker: every decision fades instead of switching.
python ink_seq.py DIR [--key .47] [--core .31] [--line 1] [--dots 1] [--bg 146,198,226] [--jobs 6]
DIR holds ids_0000.png.. (rendered at twice the size, 1 sample), col_0000.png.., light_0000.png..; writes DIR/ink_0000.png..   Normally run by toon.sh.
ids colour = ink_id(obj, part, line) of noki.pipe: R object, G part (30 = no light and shade on it), B line weight."""
import argparse, glob, os, sys
import numpy as np
from PIL import Image
from scipy import ndimage as nd
ap = argparse.ArgumentParser(); ap.add_argument('dir')
for n, d in (('key', .47), ('core', .31), ('line', 1.), ('dots', 1.)): ap.add_argument('--' + n, type=float, default=d)
ap.add_argument('--bg', default='146,198,226'); ap.add_argument('--jobs', type=int, default=6); ap.add_argument('--alpha', type=int, default=0)
step = lambda x, a, w: np.clip((x - a) / w + .5, 0, 1)

def ink(job):
    n, a = job; L = lambda p: np.asarray(Image.open(os.path.join(a.dir, p + n)).convert('RGB'))
    ids, col, light = L('ids_').astype(int), L('col_') / 255., L('light_').astype(float).mean(2) / 255
    H, W = light.shape; k = W / 540; HH, WW = ids.shape[:2]; q = WW / W; K = k * q                  # K: one 540-wide pixel in the ids picture
    obj, part, wt = ids[..., 0] // 8, ids[..., 1] // 8, ids[..., 2] / 120.
    empty = ids.max(2) < 3; code = np.where(empty, 0, 1 + obj * 32 + part); wt = np.where(empty, 0, wt)
    # lines: where the part changes from one pixel to the next. Thick between objects (the heavier side counts), thin inside one (the lighter side counts)
    thick = np.zeros((HH, WW)); inner = np.zeros((HH, WW))
    for ax in (0, 1):
        A = [slice(None)] * 2; C = [slice(None)] * 2; A[ax] = slice(None, -1); C[ax] = slice(1, None); A, C = tuple(A), tuple(C)
        d = code[A] != code[C]; o = d & ((obj[A] != obj[C]) | (empty[A] != empty[C])); i = d & ~o
        sand = (obj[A] == 22) | (obj[C] == 22); t = np.where(o, np.where(sand, .16, np.where((obj[A] == 25) | (obj[C] == 25), 1.15, np.maximum(wt[A], wt[C]) * 2.7)), 0); thick[A] = np.maximum(thick[A], t)
        t = np.where(i, np.minimum(wt[A], wt[C]) * 1.75, 0); inner[A] = np.maximum(inner[A], t)
    lab, m = nd.label(nd.binary_dilation(inner > 0, iterations=max(1, int(K))))                    # crumbs fade out by their size, so none pops
    if m:
        size = nd.sum(inner > 0, lab, np.arange(m + 1)); inner = inner * np.clip((size[lab] - 8 * K) / (22 * K), 0, 1)
    line = np.zeros((HH, WW))
    for t in (thick, inner):
        on = t > .08
        if not on.any(): continue
        dist, (iy, ix) = nd.distance_transform_edt(~on, return_indices=True); r = nd.gaussian_filter(t, .1)[iy, ix] * K * a.line
        line = np.maximum(line, np.clip((r - dist) / (1.0 * K) + .5, 0, 1) * np.clip(r / (.6 * K), 0, 1))
    small = lambda m: np.asarray(Image.fromarray(m.astype('float32')).resize((W, H), Image.BOX))
    line = small(line)[..., None]; none = small(empty * 1.)[..., None]; flat = small((part == 30) * 1.)[..., None]
    # light and shade in two steps, dots in the shadow. The dots are fixed to the page, like print
    light = nd.gaussian_filter(light, .8 * k); lit, core = step(light, a.key, .035), step(light, a.core, .035)
    y, x = np.mgrid[0:H, 0:W]; p = 6.2 * k * a.dots; u, v = (x + y) / 1.414 / p, (x - y) / 1.414 / p
    half = step(.40 - np.hypot(u - np.round(u), v - np.round(v)), 0, .12) * (1 - lit)
    tone = (1 - (1 - lit) * .13 - (1 - core) * .12 - half * .10)[..., None]; shade = (1 - lit)[..., None]
    dark = step(.32 - col.max(2), 0, .06)[..., None]
    bright = col * tone * (1 - shade * (1 - np.array([.90, .95, 1.06])))
    ink_ = col + lit[..., None] * np.array([.055, .065, .085]) + step(light, .66, .03)[..., None] * .07
    img = bright * (1 - dark) + ink_ * dark; img = img * (1 - flat) + col * flat
    img = img * (1 - none) + np.array([int(c) for c in a.bg.split(',')]) / 255. * none
    img = img * (1 - line) + line * np.array([.03, .03, .04])
    out = (img.clip(0, 1) * 255 + .5).astype('uint8')
    if a.alpha: out = np.dstack([out, ((1 - none[..., 0] * (1 - line[..., 0])) * 255 + .5).astype('uint8')])
    Image.fromarray(out).save(os.path.join(a.dir, 'ink_' + n))

if __name__ == '__main__':
    a = ap.parse_args(); names = sorted(os.path.basename(p)[4:] for p in glob.glob(os.path.join(a.dir, 'ids_*.png')))
    if sys.platform == 'win32':
        import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
    from multiprocessing import Pool
    with Pool(a.jobs) as pool: pool.map(ink, [(n, a) for n in names], chunksize=2)
    print('inked', len(names), 'frames in', a.dir)
