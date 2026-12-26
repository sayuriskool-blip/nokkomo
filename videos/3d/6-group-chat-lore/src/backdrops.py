"""tex/bg-*.png: what is printed on the back walls of the real rooms."""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from printed import *
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); os.makedirs('tex', exist_ok=True)
W = 1200
# 1 whisper: violet night, a pool of light, stars
i = flat(W, W, '#3d2085'); i = dots(i, '#5a35b0', lambda x, y, r: 1.15 - r * 1.05, .045); i = dots(i, '#7a52d6', lambda x, y, r: .95 - r * 1.7, .045); save(i, 'tex/bg-p1.png')
# 2 gasp: hot burst
i = burst(W, W, '#ff7a1c', '#ffae2b', 11); i = dots(i, '#e8501f', lambda x, y, r: r * 1.0 - .55, .045); save(i, 'tex/bg-p2.png')
# 3 the stage
i = flat(W, W, '#7a1a6b'); i = dots(i, '#a02a86', lambda x, y, r: 1.2 - r * 1.3, .04); i = dots(i, '#4a0f52', lambda x, y, r: r * 1.1 - .55, .04); save(i, 'tex/bg-stage.png')
# desert sky: flat bands, big pale sun
i = flat(W, W, '#f7a035'); x, y, p = grid(W, W)
for k, (e, c) in enumerate([(.62, '#f9b044'), (.38, '#fbc058'), (.16, '#fdd072'), (-.02, '#fee092'), (-.16, '#ffedb4')]): i = mix(i, C(c), sm(e + .012*np.sin(x*9 + k*2) - y, p * 1.5))
i = dots(i, '#ef8a26', lambda x, y, r: (y - .45) * 1.2, .032)
d = np.hypot(x - .30, y - .16); i = mix(i, C('#fff6d8'), sm(.235 - d, p * 1.5)); i = mix(i, C('#ffffff'), sm(.185 - d, p * 1.5)); save(i, 'tex/bg-desert.png')
# the centre at the end: passion fruit gold
i = burst(W, W, '#ffc91f', '#ffe04d', 12); i = dots(i, '#ff9d1c', lambda x, y, r: r * 1.0 - .42, .04); save(i, 'tex/bg-gold.png')
i = burst(W, W, '#5b1fa8', '#6d2fc0', 16); i = dots(i, '#3a0f7a', lambda x, y, r: r * 1.0 - .25, .035); save(i, 'tex/bg-purple.png')
i = burst(W, W, '#12b5b0', '#35d0c4', 10); i = dots(i, '#0a8f97', lambda x, y, r: r * 1.0 - .5, .045); save(i, 'tex/bg-r5.png')
i = stripes(W, W, '#ff5c93', '#ff7fab', 9); i = dots(i, '#e03a78', lambda x, y, r: r * 1.0 - .5, .045); save(i, 'tex/bg-r4.png')
# title band (caption sits on it), its backs, covers
i = flat(1600, 560, '#2a0d57'); i = dots(i, '#43197f', lambda x, y, r: np.abs(x) * 1.3 - .35 + (np.abs(y) - .2) * .8, .022); i = lines(i, '#5e2aa6', n=90, r0=.62, w=.30); save(i, 'tex/bg-title.png')
i = flat(W, W, '#ffd23f'); i = dots(i, '#ffb01f', lambda x, y, r: x*0 + .62, .09); save(i, 'tex/back-a.png')
i = flat(W, W, '#8a3ad6'); i = dots(i, '#a65cf0', lambda x, y, r: x*0 + .62, .09); save(i, 'tex/back-b.png')
i = flat(W, W, '#ff5c93'); i = dots(i, '#ff86b0', lambda x, y, r: x*0 + .62, .09); save(i, 'tex/back-c.png')
i = lines(flat(W, W, '#ffffff'), '#0d0d12', n=70, r0=.18, w=.55); save(i, 'tex/bg-impact.png')
print('backdrops ok')
