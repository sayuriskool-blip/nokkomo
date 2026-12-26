"""Living panels: loops (work/loops/ink_*.png with alpha) over printed backdrops -> tex/pic/<panel>_<k>.png, k = frames at 12 fps from T = 6.3 s.
At T_ALL every panel drops its loop and gasps. python pics.py [width of the pictures]"""
import json, os, sys
import numpy as np
from PIL import Image
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from printed import *
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); os.makedirs('tex/pic', exist_ok=True)
T0, FPS, N, T_ALL = 6.3, 12, 45, 8.70
TW = int(sys.argv[1]) if len(sys.argv) > 1 else 300
chat, laugh, jump, walk, shout, peek, whisp, munch, dance, lens, spin, cant, duck = range(13)
P = {   # palettes: base, second, dots / lines
 'gold': ('#ffc71f', '#ffde4a', '#ff9a1a'), 'orange': ('#ff8424', '#ffa238', '#f0601a'), 'pink': ('#ff4f8b', '#ff78a8', '#e22f70'), 'mag': ('#d62a92', '#ea4fae', '#a81673'),
 'vio': ('#8436d8', '#9c54ea', '#6420b4'), 'pur': ('#5a22a8', '#6e34c2', '#43158a'), 'ind': ('#3a2a9c', '#4b3cb8', '#291c7c'), 'teal': ('#14b4b4', '#3fd0c8', '#0b8e98'), 'mint': ('#7be0c0', '#a2efd6', '#4cc6a4')}
# passion fruit from the inside out: gold and orange next to the centre, then pink, violet, and the dark purple skin; teal as the spark
PLAN = {'T20': (chat, 'orange', 'burst'), 'T21': (lens, 'gold', 'dots'), 'T22': (jump, 'pink', 'burst'), 'T23': (duck, 'teal', 'dots'), 'T24': (shout, 'orange', 'lines'),
 'B10': (dance, 'gold', 'stripes'), 'B11': (shout, 'pink', 'lines'), 'B12': (peek, 'teal', 'dots'), 'B13': (laugh, 'gold', 'burst'), 'B14': (munch, 'orange', 'dots'),
 'T10': (walk, 'vio', 'wind'), 'T11': (laugh, 'mag', 'dots'), 'T12': (peek, 'gold', 'dots'), 'T13': (whisp, 'vio', 'dots'), 'T14': (spin, 'pink', 'burst'), 'T15': (chat, 'vio', 'burst'),
 'B20': (cant, 'mag', 'lines'), 'B21': (jump, 'vio', 'burst'), 'B22': (chat, 'pink', 'stripes'), 'B23': (spin, 'gold', 'dots'), 'B24': (lens, 'vio', 'burst'), 'B25': (walk, 'mag', 'wind'),
 'B30': (peek, 'pur', 'dots'), 'B31': (munch, 'ind', 'dots'), 'B32': (jump, 'pur', 'burst'), 'B33': (shout, 'teal', 'lines'), 'B34': (laugh, 'pur', 'stripes'), 'B35': (cant, 'ind', 'lines'), 'B36': (dance, 'pur', 'burst')}
def backdrop(w, h, pal, kind, ph, seed):
    a, b, c = P[pal]
    if kind == 'burst': return dots(burst(w, h, a, b, 9, ph * .7), c, lambda x, y, r: r * 1.0 - .62, .09)
    if kind == 'dots': return dots(flat(w, h, a), b, lambda x, y, r: 1.05 - np.hypot(x, y * 1.2) * 1.0, .11, .7854 + 0 * ph)
    if kind == 'lines': return lines(flat(w, h, a), b, int(ph * 12) * 7, 44, .42, seed=seed, w=.5)
    if kind == 'stripes': return stripes(w, h, a, b, 7, ph)
    return wind(dots(flat(w, h, a), c, lambda x, y, r: -y * 1.0 - .2, .09), b, ph / 2, 10, seed)
def one(i):
    p = i; nm = p['name']; lp, pal, kind = PLAN[nm]; idx = p['idx']; w = TW; h = max(40, int(round(w / p['aspect']))); S = 2
    for k in range(N):
        T = T0 + k / FPS; g = int(round((T - T_ALL) * FPS)) - (idx % 3 == 2)
        ph = k / FPS
        if g >= 0: L, q = 13 + (0 if abs(p['x']) < .12 else 1 if p['x'] < 0 else 2), min(g + 1, 23) if g < 10 else 10 + (g - 10) % 12
        else: L, q = lp, (k + idx * 7) % 24
        if nm == 'T23': L, q = duck, (k + 3) % 24
        if L in (chat, peek, whisp, lens): q = {14: 13, 15: 13, 16: 17}.get(q, q)      # the old closed eyes look blank: leave those frames out
        kd = 'lines' if g >= 0 and L != duck else kind
        bg = backdrop(w * S, h * S, pal, kd, ph, idx)
        im = Image.open('work/loops/ink_%04d.png' % (L * 24 + q)); a = im.width / im.height
        # cover: as wide as the panel; what is higher than the panel is cut, a little more at the bottom
        W = w * S; H = int(W / a); 
        if H < h * S: H = h * S; W = int(H * a)
        im = np.asarray(im.resize((W, H), Image.LANCZOS)).astype(float) / 255; x0 = (W - w * S) // 2; y0 = int((H - h * S) * (.30 if L not in (walk, jump, spin, dance, duck) else .5)); im = im[y0:y0 + h * S, x0:x0 + w * S]
        # white print edge around the figure, like a cut-out sticker? no: straight ink on colour
        img = bg * (1 - im[..., 3:]) + im[..., :3] * im[..., 3:]; save(img, f'tex/pic/{nm}_{k}.png', S)
    return nm
if __name__ == '__main__':
    info = json.load(open('layout.json'))
    for k, p in enumerate(info): p['idx'] = k
    import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
    with Pool(8) as pool: print(len(pool.map(one, [p for p in info if p['name'] in PLAN], chunksize=1)), 'living panels,', N, 'pictures each')
