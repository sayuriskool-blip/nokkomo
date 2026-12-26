"""shared-noki/noki.pipe -> src/noki6.pipe: toon by default, plus an outer transform X so that a Noki can ride on a folding panel."""
import os
here = os.path.dirname(os.path.abspath(__file__))
s = open(os.path.join(here, '../../shared-noki/noki.pipe'), encoding='utf-8').read()
def sub(a, b):
    global s
    assert a in s, a[:60]
    s = s.replace(a, b, 1)
sub('look_ = "fur"', 'look_ = "toon"')
sub('def _put(m, W) = m | scale(W[8]/sqrt(W[7]), W[8]/sqrt(W[7]), W[8]*W[7]) | rot(W[5], W[4], 0) | rot(0, 0, W[3]) | move(W[0], W[1], W[2])',
    '''# X = (k, phi, tau, spin, x, y, z): panel transform (scale, fold direction, fold angle, spin in the panel's plane, place). 0 = none
def _out(m, X) = m if X == 0 else (m | scale(X[0]) | move(X[4], X[5], X[6])) if (X[2] == 0 and X[3] == 0) else (m | scale(X[0]) | rot(0, X[1]+X[3], 0) | rot(0, 0, X[2]) | rot(0, -X[1], 0) | move(X[4], X[5], X[6]))
def _put(m, W) = _out(m | scale(W[8]/sqrt(W[7]), W[8]/sqrt(W[7]), W[8]*W[7]) | rot(W[5], W[4], 0) | rot(0, 0, W[3]) | move(W[0], W[1], W[2]), W[9])''')
sub('hair=(0,0), obj=1, line=1, nm="noki",', 'hair=(0,0), obj=1, line=1, nm="noki", X=0,')
sub('W=[at[0],at[1],at[2],yaw,roll,pitch,0,squash,size],', 'W=[at[0],at[1],at[2],yaw,roll,pitch,0,squash,size,X],')
sub('lerp(1,W[7],0.35),W[8]])', 'lerp(1,W[7],0.35),W[8],W[9]])')
open(os.path.join(here, 'noki6.pipe'), 'w', encoding='utf-8').write(s)
print('patched')
