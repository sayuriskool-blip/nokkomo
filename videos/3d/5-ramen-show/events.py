"""Writes events.json for make-audio.mjs: when things land, by pose, straight from the picture's own data."""
import json, io, contextlib
with contextlib.redirect_stdout(io.StringIO()): import anim as A
from tl import *
import gen_set as G
E = {}
tiles = []
for (x, z) in G.TILES:                      # behind the wave: pops into place 1 pose after the crest has passed it
    k = [p for p in range(S['wave'], S['hero']) if x - front(p) - skew_wall(z) < -.035]
    if k and abs(x) < .45 and z < .95: tiles.append([k[0] + 1, round(x, 3)])
E['tiles_in'] = tiles
E['appear'] = {n: next((p for p in range(76, 102) if A.O[n][p][0] > 0 and (n != 'btl' or A.O[n][p][4] == A.BTL[0]) and (n != 'bowl' or A.O[n][p][3] == 0)), 0) for n in ('pot', 'cup', 'bowl', 'btl', 'clk', 'win')}
E['front'] = [round(float(front(p)), 3) for p in range(120)]
json.dump(E, open('events.json', 'w')); print(E['appear'], len(tiles))
