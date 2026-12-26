import re
p='src/base.py'; s=open(p).read()
s=s.replace("def pose(v, roll, yaw):", '''def relax(v, f, n=40):
    """Taubin smoothing: takes out the voxel ripple of smooth_add without shrinking the shape."""
    from scipy.sparse import coo_matrix, diags
    i = np.concatenate([[q[k] for k in range(len(q))] for q in f]); j = np.concatenate([[q[(k + 1) % len(q)] for k in range(len(q))] for q in f])
    A = coo_matrix((np.ones(len(i)), (i, j)), shape=(len(v),) * 2).tocsr(); A = ((A + A.T) > 0).astype(float)
    L = diags(1 / np.asarray(A.sum(1)).ravel()) @ A
    for _ in range(n): v = v + .5 * (L @ v - v); v = v - .53 * (L @ v - v)
    return v

def pose(v, roll, yaw):''')
s=s.replace("    v, f = bob_mesh(s, name + '_raw')\n","    v, f = bob_mesh(s, name + '_raw'); v = relax(v, f)\n")
s=s.replace("def body(name,", '''def foot():
    v, f = bob_mesh("""
def toe(a, l) = sphere(1, segs=32, rings=20) | scale(0.0118, 0.021, 0.0105) | move(0, -l, 0) | rot(0, 0, a)
foot = sphere(1, segs=32, rings=20) | scale(0.023, 0.027, 0.0125) | smooth_add(toe(0, 0.031), 0.0035, voxel_size=0.001) | smooth_add(toe(36, 0.028), 0.0035, voxel_size=0.001) | smooth_add(toe(-36, 0.028), 0.0035, voxel_size=0.001)
""", 'foot_raw'); v = relax(v, f, 25)
    write_obj(os.path.join(B, 'foot.obj'), v, v[:, :2] * 0, f)

def body(name,''')
open(p,'w',newline='\n').write(s)

p='src/looks.py'; s=open(p).read()
s=s.replace("from base import body, B","from base import body, foot, B")
# beak: a diamond from the front, as in the kit
s=s.replace("def sm(q) = 0.0045 * q * q","def sm(q) = 0.0040 * q * q\ndef pk(x) = max(0, x) ** 1.45")
s=re.sub(r"def usec.*\n", "def usec(d, w, h) = [(w * cos(radians(a)), -d, (h * pk(sin(radians(a))) if a < 180 else 0.0022 * sin(radians(a))) + sm(cos(radians(a))) - 0.13 * d) for a in range(0, 360, 10)]\n", s)
s=re.sub(r"def lsec.*\n", "def lsec(d, w, h) = [(w * cos(radians(a)), -d, (0.0012 * sin(radians(a)) if a < 180 else -h * pk(-sin(radians(a)))) + sm(cos(radians(a))) - 0.0030 - 0.17 * d) for a in range(0, 360, 10)]\n", s)
s=s.replace("0.033 * prof(i, 14), 0.0185 *","0.0325 * prof(i, 14), 0.0235 *").replace("0.028 * prof(i, 14), 0.0135 *","0.0275 * prof(i, 14), 0.0185 *")
# feet from the smoothed mesh
s=re.sub(r"def toe\(.*\n","",s)
s=re.sub(r"def foot\(s\).*\n", "def foot(s) = load(\"foot.obj\") | smooth(80) | scale({foot}) | rot(0, 0, s * 16) | move(s * {.049*sx:.5f}, {-.034*sx:.5f}, 0.0115)\n", s)
# raised flipper shows its broad side
s=s.replace("'rot(0, 128, 0) | rot(0, 0, 14)' if wave","'rot(0, 0, 68) | rot(0, 122, 0) | rot(0, 0, 10)' if wave").replace("{(.122 if wave else .134)*sz:.5f}","{(.126 if wave else .134)*sz:.5f}")
# short strand gets the kit's round leaf tip
s=s.replace("[0.0042 + 0.0034 * sin(pi * (i / 16) ** 0.8) - 0.0022 * (i / 16) for i in range(17)]","[0.0040 + 0.0036 * sin(pi * (i / 16) ** 1.1 * 0.88) for i in range(17)]")
s=s.replace("def out(spp, bounces=8, extra=''):","def out(spp, bounces=8, extra=', exposure=0.75'):")
s=s.replace("for k in [a for a in sys.argv[1:]","foot()\nfor k in [a for a in sys.argv[1:]")
# toon: three clean passes, inked afterwards
a=s.index("def ink_toon():"); b=s.index("ALL = dict(")
s=s[:a]+'''def ink_toon():
    """Three clean passes (colour, light, part ids); ink.py turns them into inked 3D."""
    body('toon', black=(46, 46, 50), white=(255, 255, 255), blush=(249, 160, 172), blush_soft=.0004)
    P = 'smooth(50)\\n' + parts(eye=1.06, hair=1.1, foot=1.08)
    cam = [l for l in studio().splitlines() if l.startswith('camera')][0].replace(', aperture=0.006', '')
    dark = 'light("point", at=(0, 0, 9), power=0.0001)\\nworld(color=(0, 0, 0), strength=0)\\n' + cam + '\\n'
    flat = out(64, extra=', denoise=false, bloom=0, exposure=0').replace('agx', 'none')
    names = ('body', '_fl', '_hair', '_eyes', '_up', '_lo', '_feet')
    src = lambda k: 'load("toon.obj") | smooth(80)' if k == 'body' else k
    g, o1, o2 = (46/255, 46/255, 50/255), (.98, .60, .16), (.93, .49, .10)
    ids = dict(zip(names, [(1, 0, 0), (0, 1, 0), (0, 0, 1), (1, 1, 0), (0, 1, 1), (1, 0, 1), (1, 1, 1)]))
    alb = dict(zip(names, [None, g, g, (.03, .03, .035), o1, o2, o1]))
    e = 'def e(m, c) = mat(m, color=(0, 0, 0), emissive=c, emission=1, roughness=1, wear=0)\\n'
    run('4b-ids', P + e + ''.join(f'i{k} = {src(k)} | e({c})\\n' for k, c in ids.items()) + dark + flat)
    run('4c-colour', P + e + ''.join(f'i{k} = {src(k)} | ' + (f'e({c})' if c else 'mat(color=(0, 0, 0), texture="toon.png", emissive=(1, 1, 1), emission=1, roughness=1, wear=0)') + '\\n' for k, c in alb.items()) + 'spark = _spark | e((1, 1, 1))\\n' + dark + flat)
    run('4a-light', P + ''.join(f'i{k} = {src(k)} | mat(color=(0.7, 0.7, 0.7), roughness=1, wear=0)\\n' for k in names) + studio(bg='#b3b3b3', key=20, fill=3, rim=0.01, rim2=0.01, amb=.25) + out(256, extra=', exposure=0').replace('agx', 'none'))

'''+s[b:]
open(p,'w',newline='\n').write(s)
