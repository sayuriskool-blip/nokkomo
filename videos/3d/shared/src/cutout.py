"""python src/cutout.py picture.png out.obj : a flat card cut to the picture's own alpha outline, 1.0 high, base z=0, centred on x, facing -Y, with UVs.
Use it with texture=picture.png (the picture itself is untouched)."""
import subprocess, sys
import numpy as np
p, out = sys.argv[1:3]
w, h = map(int, subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', p]).decode().strip().split(',')[:2])
a = np.frombuffer(subprocess.check_output(['ffmpeg', '-v', 'error', '-i', p, '-f', 'rawvideo', '-pix_fmt', 'rgba', '-']), np.uint8).reshape(h, w, 4)[..., 3] / 255.
T = .6
def spans(r):
    s, x = [], 0; on = False
    for x in range(w):
        v, q = r[x], (r[x - 1] if x else 0)
        if (v > T) != on:
            e = x - .5 + (T - q) / (v - q) if x and v != q else float(x)
            if not on: st = e
            elif e - st > 1: s.append((st, e))
            on = not on
    if on: s.append((st, float(w)))
    return s
rows = [spans(r) for r in a]; V, F = [], []
for y in range(h - 1):
    A, B = rows[y], rows[y + 1]
    for i, (l, r) in enumerate(A):
        c = [(max(0, min(r, R) - max(l, L)), L, R) for L, R in B]
        o, L, R = max(c) if c else (0, l, r)
        if not o or abs(L - l) > 6 or abs(R - r) > 6: L, R = l, r
        k = len(V); V += [(L, y + 1.5), (R, y + 1.5), (r, y + .5), (l, y + .5)]; F += [(k, k + 1, k + 2), (k, k + 2, k + 3)]
with open(out, 'w') as f:
    for x, y in V: f.write('v %.5f 0 %.5f\n' % ((x - w / 2) / h, 1 - y / h))
    for x, y in V: f.write('vt %.5f %.5f\n' % (x / w, 1 - y / h))
    f.write('vn 0 -1 0\n')
    for t in F: f.write('f ' + ' '.join(f'{i+1}/{i+1}/1' for i in t) + '\n')
print(out, len(F), 'tris')
