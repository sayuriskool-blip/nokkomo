"""tex/room/<panel>_<k>.png: back walls of the real rooms, cut to the panel, the bursts turning under dots that stay fixed like print."""
import os, sys, json
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from printed import *
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); os.makedirs('tex/room', exist_ok=True)
A = {p['name']: p['aspect'] for p in json.load(open('layout.json'))}
rad = np.radians; S = 2
def size(nm, w): return w * S, int(round(w / A[nm])) * S
w, h = size('P1', 560)
i = flat(w, h, '#3d2085'); i = dots(i, '#5a35b0', lambda x, y, r: 1.15 - r * 1.05, .055); i = dots(i, '#7a52d6', lambda x, y, r: .95 - r * 1.5, .055); save(i, 'tex/room/P1_0.png', S)
w, h = size('P2', 560)
for k in range(33): i = burst(w, h, '#ff7a1c', '#ffae2b', 11, rad(k / 33 * 360 / 11)); i = dots(i, '#e8501f', lambda x, y, r: r * 1.0 - .45, .055); save(i, f'tex/room/P2_{k}.png', S)
w, h = size('R5', 260)
for k in range(31): i = burst(w, h, '#12b5b0', '#35d0c4', 10, -rad(k / 31 * 36)); i = dots(i, '#0a8f97', lambda x, y, r: r * 1.0 - .4, .07); save(i, f'tex/room/R5_{k}.png', S)
w, h = size('R4', 260)
i = stripes(w, h, '#ff5c93', '#ff7fab', 9); i = dots(i, '#e03a78', lambda x, y, r: r * 1.0 - .4, .07); save(i, 'tex/room/R4_0.png', S)
w, h = size('P3', 520)
for k in range(28): i = burst(w, h, '#ffc91f', '#ffe04d', 12, rad(k / 28 * 30)); i = dots(i, '#ff9d1c', lambda x, y, r: r * 1.0 - .42, .045); save(i, f'tex/room/P3_{k}.png', S)
print('rooms ok')
