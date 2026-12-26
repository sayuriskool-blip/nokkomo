"""Five 3D looks for Noki. Usage: looks.py [look ...] [--final]   (writes renders/<look>.png)"""
import sys, os, subprocess
import numpy as np
from PIL import Image
from base import body, foot, fingerprints, B, HERE, NECK
R = os.path.join(HERE, '..', 'renders'); BIN = os.path.expanduser('~/.local/bin/')
FINAL = '--final' in sys.argv
ROLL, YAW = -5, 8

def parts(sx=1.0, sz=1.0, hsx=1.0, hsz=1.0, eye=1.0, beak=1.0, foot=1.0, sparkle=1.0, wave=True, hair=1.0, eyeflat=.5):
    """Everything but the body, as Bob script with unmaterialled parts named _eyes _spark _up _lo _mouth _feet _fl _hair."""
    ez = .212*sz + .007; ex = .057*hsx*sx
    ey = -.102*hsx*sx*np.sqrt(max(0, 1 - (ex/(.122*hsx*sx))**2 - ((ez - .212*sz)/(.103*hsx*sz))**2))
    az = np.degrees(np.arctan((ex/(.122*sx*hsx)**2) / (-ey/(.102*sx*hsx)**2)))
    r = .0225*eye*hsx
    bz = .212*sz - .030*hsx*sz; by = -.102*hsx*sx*np.sqrt(1 - (.03/.103)**2) + .006
    return f"""
def head(m) = m | rot(0, {ROLL}, 0, origin=(0, 0, {NECK})) | rot(0, 0, {YAW})
def onface(m, s) = m | rot(0, 0, s * {az:.2f}) | move(s * {ex:.5f}, {ey:.5f}, {ez:.5f})
_eyes = join([sphere({r:.5f}, segs=64, rings=40) | scale(1, {eyeflat}, 1.04) | onface(s) for s in (-1, 1)]) | head()
def disc(q, x, z) = sphere(q, segs=32, rings=16) | scale(1, 0.35, 1) | move(x, {-r*eyeflat*.90:.5f}, z)
_spark = join([join(disc({r*.30*sparkle:.5f}, {r*.30:.5f}, {r*.36:.5f}), disc({r*.15*sparkle:.5f}, {-r*.34:.5f}, {-r*.42:.5f})) | onface(s) for s in (-1, 1)]) | head()
def sm(q) = 0.0040 * q * q
def pk(x) = max(0, x) ** 1.45
def usec(d, w, h) = [(w * cos(radians(a)), -d, (h * pk(sin(radians(a))) if a < 180 else 0.0022 * sin(radians(a))) + sm(cos(radians(a))) - 0.13 * d) for a in range(0, 360, 10)]
def lsec(d, w, h) = [(w * cos(radians(a)), -d, (0.0012 * sin(radians(a)) if a < 180 else -h * pk(-sin(radians(a)))) + sm(cos(radians(a))) - 0.0030 - 0.17 * d) for a in range(0, 360, 10)]
def prof(i, n) = sqrt(max(0.0004, 1 - (i / n) ** 1.7))
_up = loft([usec(0.042 * i / 14, 0.0325 * prof(i, 14), 0.0235 * prof(i, 14) ** 1.2) for i in range(15)]) | scale({beak}) | move(0, {by:.5f}, {bz:.5f}) | head()
_lo = loft([lsec(0.035 * i / 14, 0.0275 * prof(i, 14), 0.0185 * prof(i, 14) ** 1.2) for i in range(15)]) | scale({beak}) | move(0, {by:.5f}, {bz:.5f}) | head()
def foot(s) = load("foot.obj") | smooth(80) | scale({foot}) | rot(0, 0, s * 16) | move(s * {.049*sx:.5f}, {-.034*sx:.5f}, 0.0115)
_feet = join(foot(-1), foot(1))
_pad = sphere(1, segs=48, rings=32) | scale(0.0135, 0.026, {.047*sz:.4f}) | move(0, 0, {-.036*sz:.4f})
_fl = join(_pad | rot(0, -34, 0) | rot(0, 0, -8) | move({.088*sx:.5f}, -0.008, {.134*sz:.5f}), _pad | {'rot(0, 0, 68) | rot(0, 122, 0) | rot(0, 0, 10)' if wave else 'rot(0, 34, 0)'} | move({-.088*sx:.5f}, -0.012, {(.126 if wave else .134)*sz:.5f}))
_hs = tube(resample(spline([(0.002, 0, -0.006), (-0.005, 0, 0.012), (-0.013, 0, 0.034)], 8), 16), [0.0040 + 0.0036 * sin(pi * (i / 16) ** 1.1 * 0.88) for i in range(17)], segs=24, cap=round)
_hl = tube(resample(spline([(-0.001, 0, -0.006), (0.006, 0, 0.018), (0.021, 0, 0.037), (0.042, 0, 0.044)], 8), 20), [0.0042 + 0.0050 * sin(pi * (i / 20) ** 1.3 * 0.85) for i in range(21)], segs=24, cap=round)
_hair = join(_hs, _hl) | scale({hair}) | scale(1, 0.75, 1) | move(0, 0, {(.212 + .103*hsx)*sz:.5f}) | head()
"""

STUDIO = """
_prof = [(-3, -0.02), (0.5, -0.02)] + [(0.5 + 0.6 * sin(radians(a)), 0.58 - 0.6 * cos(radians(a))) for a in range(0, 91, 5)] + [(1.1, 3), (1.15, 3), (1.15, -0.06), (-3, -0.06)]
cyc = extrude2d(_prof, -4, 4) | rot(90, 0, 90) | move(0, 0, 0.02) | mat(color="%s", roughness=0.8)
light("area", at=(-0.75, -0.95, 0.95), look=(0, 0, 0.17), size=0.55, power=%g, color=(1, 0.94, 0.86))
light("area", at=(0.95, -0.75, 0.45), look=(0, 0, 0.17), size=0.8, power=%g, color=(0.90, 0.95, 1))
light("area", at=(0.45, 0.62, 0.75), look=(0, 0, 0.2), size=0.35, power=%g, color=(1, 0.97, 0.92))
light("area", at=(-0.55, 0.60, 0.60), look=(0, 0, 0.2), size=0.35, power=%g, color=(0.85, 0.93, 1))
world(color=(0.86, 0.91, 0.96), strength=%g)
camera((0.16, -1.42, 0.30), (0.0, 0, 0.182), fov=%g, aperture=0.006)
"""
def studio(bg='#92C6E2', key=17, fill=6, rim=15, rim2=10, amb=.35, fov=18.5): return STUDIO % (bg, key, fill, rim, rim2, amb, fov)
SNOWFIELD = '''
drift = terrain(5, 5, 0.075, res=160, seed=11, octaves=4, scale=0.75, flat=(0, 0, 0.16)) | move(0, 0, -0.004) | mat("snow", color=(0.90, 0.93, 0.97), roughness=0.75, subsurface=0.4, sss_radius=0.012, shader="noise", color2=(0.86, 0.90, 0.96), scale=240, bump=0.10)
light("area", at=(-0.80, -0.95, 0.80), look=(0, 0, 0.2), size=0.5, power=17, color=(1, 0.93, 0.84))
light("area", at=(0.75, 0.70, 0.42), look=(0, 0, 0.2), size=0.30, power=46, color=(1, 0.66, 0.34))
light("area", at=(-0.70, 0.62, 0.60), look=(0, 0, 0.2), size=0.35, power=20, color=(0.55, 0.75, 1))
world(top=(0.10, 0.22, 0.42), horizon=(0.86, 0.62, 0.52), bottom=(0.6, 0.65, 0.75), strength=0.55)
snow(amount=0.5, size=0.6)
camera((0.16, -1.42, 0.24), (0.0, 0, 0.212), fov=21, aperture=0.012)
'''
def out(spp, bounces=8, extra=', exposure=0.45'): return f'render(size=({"1080, 1350" if FINAL else "540, 675"}), spp={spp if FINAL else max(24, spp//4)}, bounces={bounces}, ground=false, tonemap=agx{extra})\n'
EYES = 'spark = _spark | mat(color=(1, 1, 1), emissive=(1, 1, 1), emission=1.1, roughness=0.3)\n'

def run(name, script, gpu=True):
    p = os.path.join(B, name + '.pipe'); open(p, 'w', newline='\n').write(script); o = os.path.join(B if name[:2] in ('4a', '4b', '4c') else R, name + '.png')
    if gpu: c = ['C:/Program Files/Git/bin/bash.exe', '/c/Users/PC/Nokkomo-3D/tools/gpu-render.sh', '--gpu', '--out', o, p]
    else: c = [BIN + 'bob.exe', 'eval', '-q', '--render', o, p]
    r = subprocess.run(c, capture_output=True, text=True, cwd=B, creationflags=0 if gpu else 0x4000)   # CPU: below-normal priority
    print(name, r.returncode, (r.stdout + r.stderr).strip()[-700:])

def film_fur():
    body('fur', black=(13, 13, 17), white=(244, 243, 240), blush=(246, 150, 160), soft=.0012, blush_soft=.0035)
    run('1-film-fur', 'smooth(50)\n' + parts(eye=1.06) + """
body = load("fur.obj") | smooth(80) | mat(color=(1, 1, 1), texture="fur.png", roughness=0.9) | fur(length=0.0105, density=5, thick=0.00022, lift=0.42, clump=0.32, jitter=0.45, lie=(0, 0, -1))
flip = _fl | mat(color=(0.051, 0.051, 0.067), roughness=0.9) | fur(length=0.008, density=5, thick=0.00022, lift=0.35, clump=0.3, jitter=0.4)
hair = _hair | mat(color=(0.045, 0.045, 0.06), roughness=0.7) | fur(length=0.0032, density=7, thick=0.0002, lift=0.22, lie=(0.5, 0, 1))
eyes = _eyes | mat(color=(0.018, 0.014, 0.014), roughness=0.03, clearcoat=1)
up = _up | mat(color=(0.96, 0.55, 0.12), roughness=0.38, clearcoat=0.3, subsurface=0.35, sss_radius=0.004)
lo = _lo | mat(color=(0.90, 0.46, 0.09), roughness=0.4, clearcoat=0.3, subsurface=0.35, sss_radius=0.004)
feet = _feet | mat(color=(0.95, 0.53, 0.12), roughness=0.5, subsurface=0.35, sss_radius=0.004, shader="voronoi", color2=(0.92, 0.49, 0.10), scale=260, bump=0.02)
""" + EYES + studio(bg='#7DBBDD', key=21, fill=5, rim=20, rim2=13, amb=.28) + out(40), gpu=False)

def vinyl_toy():
    body('vinyl', black=(22, 23, 27), white=(250, 250, 250), blush=(255, 140, 158), blush_soft=.0006)
    run('2-vinyl-toy', 'smooth(50)\n' + parts(eye=1.12, foot=1.12, hair=1.12) + """
def vinyl(m, c) = mat(m, color=c, roughness=0.16, clearcoat=1, wear=0)
body = load("vinyl.obj") | smooth(80) | mat(color=(1, 1, 1), texture="vinyl.png", roughness=0.16, clearcoat=1, wear=0)
flip = _fl | vinyl((0.086, 0.09, 0.106))
hair = _hair | vinyl((0.086, 0.09, 0.106))
eyes = _eyes | vinyl((0.01, 0.01, 0.012))
up = _up | vinyl((1.0, 0.56, 0.08))
lo = _lo | vinyl((0.97, 0.47, 0.06))
feet = _feet | vinyl((1.0, 0.54, 0.08))
""" + EYES + studio(bg='#7DBBDD', key=19, fill=5, rim=17, rim2=12, amb=.22) + out(384, extra=', exposure=0.35').replace('agx', 'aces'))

def clay():
    rng = np.random.default_rng(4); K = rng.normal(size=(26, 3)); K = K/np.linalg.norm(K, axis=1)[:, None]*rng.uniform(45, 150, 26)[:, None]; P = rng.uniform(0, 6.28, 26)
    def lumps(v, uv, png):                              # thumb-pressed unevenness; the white is a slab laid on top
        from PIL import ImageFilter
        c = np.array([0, 0, .15]); n = v - c; n /= np.linalg.norm(n, axis=1)[:, None]
        m = np.asarray(Image.open(png).convert('L').filter(ImageFilter.GaussianBlur(9))).astype(float) / 255
        i = m[((1 - uv[:, 1]) * (m.shape[0] - 1)).astype(int), (uv[:, 0] * (m.shape[1] - 1)).astype(int)]
        return v + n * (np.sin(v @ K.T + P).sum(1) / 26 * .0075 + np.clip((i - .3) / .4, 0, 1) * .0021)[:, None]
    fingerprints(os.path.join(B, 'clay_bump.png'))
    body('clay', noise=lumps, black=(27, 27, 32), white=(248, 242, 230), blush=(238, 140, 146), blush_soft=.0008)
    run('3-stop-motion-clay', 'smooth(50)\n' + parts(eye=.96, foot=1.12, beak=1.05, hair=1.15, sparkle=1.05, eyeflat=.62) + """
def clay(m, c, k=0.0022) = m | deform(noise, amount=k, scale=45, seed=3, octaves=2) | mat("clay", color=c, roughness=0.62, sheen=0.15, subsurface=0.18, sss_radius=0.003, shader="noise", color2=(c[0] * 0.93, c[1] * 0.93, c[2] * 0.93), scale=110, bump=0.10, dirt=0.15)
body = load("clay.obj") | smooth(80) | mat("clay", color=(1, 1, 1), texture="clay.png", bump_tex="clay_bump.png", bump=2.2, roughness=0.62, sheen=0.15, subsurface=0.12, sss_radius=0.003, dirt=0.15)
flip = _fl | clay((0.105, 0.105, 0.125))
hair = _hair | clay((0.105, 0.105, 0.125), 0.0008)
eyes = _eyes | mat(color=(0.03, 0.03, 0.035), roughness=0.28)
up = _up | clay((0.93, 0.52, 0.15), 0.001)
lo = _lo | clay((0.86, 0.43, 0.11), 0.001)
feet = _feet | clay((0.92, 0.50, 0.14), 0.0014)
spark = _spark | mat("clay", color=(0.97, 0.96, 0.93), roughness=0.6)
""" + studio(bg='#86BFDD', key=24, fill=3.5, rim=9, rim2=5, amb=.2) + out(384))

def blockbuster():
    o = dict(sx=.90, sz=1.24, hsx=.80)
    body('real', black=(12, 14, 19), white=(243, 241, 236), blush=(238, 176, 172), soft=.0022, blush_soft=.006, real=True, **o)
    run('5-blockbuster', 'smooth(50)\n' + parts(eye=.98, beak=.92, foot=1.1, hair=.9, sparkle=.62, eyeflat=.55, **o) + """
body = load("real.obj") | smooth(80) | mat(color=(1, 1, 1), texture="real.png", roughness=0.7, sheen=0.4) | fur(length=0.0085, density=8, thick=0.00026, lift=0.13, clump=0.55, jitter=0.35, lie=(0, 0, -1))
flip = _fl | mat(color=(0.047, 0.055, 0.075), roughness=0.6, sheen=0.2) | fur(length=0.006, density=8, thick=0.00026, lift=0.1, clump=0.5, jitter=0.3)
hair = _hair | mat(color=(0.04, 0.045, 0.06), roughness=0.6) | fur(length=0.0045, density=8, thick=0.0002, lift=0.16, clump=0.6, lie=(0.5, 0, 1))
eyes = _eyes | mat(color=(0.045, 0.022, 0.012), roughness=0.02, clearcoat=1)
up = _up | mat(color=(0.85, 0.42, 0.10), roughness=0.3, clearcoat=0.5, subsurface=0.3, sss_radius=0.004, shader="noise", color2=(0.62, 0.26, 0.06), scale=60, bump=0.03, rough_var=0.5)
lo = _lo | mat(color=(0.78, 0.36, 0.08), roughness=0.3, clearcoat=0.5, subsurface=0.3, sss_radius=0.004, shader="noise", color2=(0.55, 0.22, 0.05), scale=60, bump=0.03, rough_var=0.5)
feet = _feet | mat(color=(0.80, 0.42, 0.13), roughness=0.55, subsurface=0.3, sss_radius=0.004, shader="voronoi", color2=(0.66, 0.32, 0.09), scale=330, bump=0.07)
""" + EYES + SNOWFIELD + out(40, extra=', exposure=0.35'), gpu=False)

def ink_toon():
    """Three clean passes (colour, light, part ids); ink.py turns them into inked 3D."""
    body('toon', black=(46, 46, 50), white=(255, 255, 255), blush=(249, 160, 172), blush_soft=.0004)
    P = 'smooth(50)\n' + parts(eye=1.06, hair=1.1, foot=1.08)
    cam = [l for l in studio().splitlines() if l.startswith('camera')][0].replace(', aperture=0.006', '')
    dark = 'light("point", at=(0, 0, 9), power=0.0001)\nworld(color=(0, 0, 0), strength=0)\n' + cam + '\n'
    flat = out(64, extra=', denoise=false, bloom=0, exposure=0').replace('agx', 'none')
    names = ('body', '_fl', '_hair', '_eyes', '_up', '_lo', '_feet')
    src = lambda k: 'load("toon.obj") | smooth(80)' if k == 'body' else k
    g, o1, o2 = (46/255, 46/255, 50/255), (.98, .60, .16), (.93, .49, .10)
    ids = dict(zip(names, [(1, 0, 0), (0, 1, 0), (0, 0, 1), (1, 1, 0), (0, 1, 1), (1, 0, 1), (1, 1, 1)]))
    alb = dict(zip(names, [None, g, g, (.03, .03, .035), o1, o2, o1]))
    e = 'def e(m, c) = mat(m, color=(0, 0, 0), emissive=c, emission=1, roughness=1, wear=0)\n'
    run('4b-ids', P + e + ''.join(f'i{k} = {src(k)} | e({c})\n' for k, c in ids.items()) + dark + flat)
    run('4c-colour', P + e + ''.join(f'i{k} = {src(k)} | ' + (f'e({c})' if c else 'mat(color=(0, 0, 0), texture="toon.png", emissive=(1, 1, 1), emission=1, roughness=1, wear=0)') + '\n' for k, c in alb.items()) + 'spark = _spark | e((1, 1, 1))\n' + dark + flat)
    run('4a-light', P + ''.join(f'i{k} = {src(k)} | mat(color=(0.7, 0.7, 0.7), roughness=1, wear=0)\n' for k in names) + studio(bg='#b3b3b3', key=20, fill=3, rim=0.01, rim2=0.01, amb=.25) + out(256, extra=', exposure=0').replace('agx', 'none'))

ALL = dict(fur=film_fur, vinyl=vinyl_toy, clay=clay, toon=ink_toon, real=blockbuster)
foot()
for k in [a for a in sys.argv[1:] if a in ALL] or ALL: ALL[k]()
