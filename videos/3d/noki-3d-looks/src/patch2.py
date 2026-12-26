p='src/base.py'; s=open(p).read()
s=s.replace("""    if noise: v = noise(v)
    write_obj(os.path.join(B, name + '.obj'), pose(v, roll, yaw), uv, f)
    paint(os.path.join(B, name + '.png'), sx=sx, sz=sz, **colours)
""","""    paint(os.path.join(B, name + '.png'), sx=sx, sz=sz, **colours)
    if noise: v = noise(v, uv, os.path.join(B, name + '.png'))
    write_obj(os.path.join(B, name + '.obj'), pose(v, roll, yaw), uv, f)
""")
a=s.index("        g = np.exp(-((z - .132)"); b=s.index("        img = Image.fromarray((a * 255)")
s=s[:a]+"""        zz = (z - .142) / np.where(z > .142, .030, .075); g = np.exp(-zz ** 2) * mm * .42      # quick at the throat, long fade down the chest
        a = a * (1 - g) + g * np.array([.98, .78, .42])
"""+s[b:]
s+='''
'''
s=s.replace("def body(name,",'''def fingerprints(path, seed=2):
    """Bump map of a hand-pressed clay skin: soft mottling and a few thumb prints."""
    rng = np.random.default_rng(seed); W, H = 1024, 2048
    def blur(r): return np.asarray(Image.fromarray((rng.random((H, W)) * 255).astype('uint8')).filter(ImageFilter.GaussianBlur(r))).astype(float)
    g = sum((lambda q: (q - q.mean()) / q.std() * w)(blur(r)) for r, w in ((3, .25), (9, .5), (26, .8))) * 12 + 128
    y, x = np.mgrid[0:H, 0:W].astype(float)
    for _ in range(34):
        cx, cy, a = rng.uniform(150, W - 150), rng.uniform(H * .5, H), rng.uniform(0, 3.14); r = rng.uniform(34, 48)
        X = (x - cx) * np.cos(a) + (y - cy) * np.sin(a); Y = (-(x - cx) * np.sin(a) + (y - cy) * np.cos(a)) * .72
        d = np.hypot(X, Y + 6 * np.sin(X / 16)); e = np.clip(1 - d / r, 0, 1) ** .6
        g += e * (9 * np.sin(d * 1.05) - 22)
    Image.fromarray(g.clip(0, 255).astype('uint8')).save(path)

def body(name,''',1)
open(p,'w',newline='\n').write(s)

p='src/looks.py'; s=open(p).read()
s=s.replace("from base import body, foot, B","from PIL import Image\nfrom base import body, foot, fingerprints, B")
# deeper, more contrasty studio
s=s.replace("extra=', exposure=0.75'","extra=', exposure=0.45'")
# fur
s=s.replace("body('fur', black=(30, 31, 36)","body('fur', black=(13, 13, 17)")
s=s.replace("flip = _fl | mat(color=(0.118, 0.122, 0.141), roughness=0.9)","flip = _fl | mat(color=(0.051, 0.051, 0.067), roughness=0.9)")
s=s.replace("hair = _hair | mat(color=(0.10, 0.10, 0.12), roughness=0.7) | fur(length=0.006, density=6, thick=0.0002, lift=0.25, lie=(0.3, 0, 1))","hair = _hair | mat(color=(0.045, 0.045, 0.06), roughness=0.7) | fur(length=0.0032, density=7, thick=0.0002, lift=0.22, lie=(0.5, 0, 1))")
s=s.replace('color2=(0.88, 0.45, 0.09), scale=260, bump=0.25)','color2=(0.92, 0.49, 0.10), scale=260, bump=0.02)')
s=s.replace("+ EYES + studio() + out(128), gpu=False)","+ EYES + studio(bg='#7DBBDD', key=21, fill=5, rim=20, rim2=13, amb=.28) + out(64), gpu=False)")
# vinyl
s=s.replace("+ EYES + studio(key=15, fill=7, rim=17, rim2=13) + out(384))","+ EYES + studio(bg='#7DBBDD', key=19, fill=5, rim=17, rim2=12, amb=.22) + out(384, extra=', exposure=0.35').replace('agx', 'aces'))")
# clay
s=s.replace("""    def lumps(v):                                       # thumb-pressed unevenness, pushed in and out from the middle
        c = np.array([0, 0, .15]); n = v - c; n /= np.linalg.norm(n, axis=1)[:, None]
        return v + n * (np.sin(v @ K.T + P).sum(1)[:, None] / 26 * .0052)
""","""    def lumps(v, uv, png):                              # thumb-pressed unevenness; the white is a slab laid on top
        from PIL import ImageFilter
        c = np.array([0, 0, .15]); n = v - c; n /= np.linalg.norm(n, axis=1)[:, None]
        m = np.asarray(Image.open(png).convert('L').filter(ImageFilter.GaussianBlur(9))).astype(float) / 255
        i = m[((1 - uv[:, 1]) * (m.shape[0] - 1)).astype(int), (uv[:, 0] * (m.shape[1] - 1)).astype(int)]
        return v + n * (np.sin(v @ K.T + P).sum(1) / 26 * .0075 + np.clip((i - .3) / .4, 0, 1) * .0021)[:, None]
    fingerprints(os.path.join(B, 'clay_bump.png'))
""")
s=s.replace("scale=170, bump=0.55, dirt=0.25)","scale=120, bump=0.035, dirt=0.15)").replace('texture="clay.png", roughness=0.62, sheen=0.15, subsurface=0.12, sss_radius=0.003, dirt=0.25)','texture="clay.png", bump_tex="clay_bump.png", bump=0.5, roughness=0.62, sheen=0.15, subsurface=0.12, sss_radius=0.003, dirt=0.15)')
s=s.replace("k=0.0016) = m","k=0.0022) = m").replace("scale=70, seed=3","scale=45, seed=3")
s=s.replace("black=(44, 44, 50), white=(240, 234, 222)","black=(38, 38, 44), white=(244, 238, 226)")
s=s.replace("+ studio(key=19, fill=4, rim=9, rim2=5, amb=.3) + out(384))","+ studio(bg='#86BFDD', key=24, fill=3.5, rim=9, rim2=5, amb=.25) + out(384))")
# blockbuster
s=s.replace("black=(27, 30, 37), white=(243, 241, 236)","black=(12, 14, 19), white=(243, 241, 236)")
s=s.replace("mat(color=(0.106, 0.118, 0.145), roughness=0.6, sheen=0.4)","mat(color=(0.047, 0.055, 0.075), roughness=0.6, sheen=0.2)").replace("mat(color=(0.09, 0.10, 0.12), roughness=0.6) | fur(length=0.007, density=8, thick=0.0002, lift=0.2, clump=0.6, lie=(0.3, 0, 1))","mat(color=(0.04, 0.045, 0.06), roughness=0.6) | fur(length=0.0045, density=8, thick=0.0002, lift=0.16, clump=0.6, lie=(0.5, 0, 1))")
s=s.replace("color2=(0.50, 0.24, 0.07), scale=330, bump=0.8)","color2=(0.66, 0.32, 0.09), scale=330, bump=0.07)").replace("scale=60, bump=0.25, rough_var=0.5)","scale=60, bump=0.03, rough_var=0.5)")
s=s.replace("studio(bg='#7FB2D0', key=14, fill=3.5, rim=22, rim2=16, amb=.25, fov=21)","studio(bg='#5E94B8', key=20, fill=2.5, rim=34, rim2=20, amb=.16, fov=21)").replace("'0.215)') + out(128), gpu=False)","'0.215)') + out(64), gpu=False)")
open(p,'w',newline='\n').write(s)
