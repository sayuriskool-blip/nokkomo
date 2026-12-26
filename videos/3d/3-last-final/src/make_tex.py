"""Pictures for "Last Final": laptop screens, flashcards, book pages, sticky notes, wall sheet (drawn as HTML, shot with local Chrome).
python src/make_tex.py   -> tex/*.png and mesh/*.obj (flat cards with UVs, facing -Y unless said)"""
import glob, os, pathlib, subprocess, tempfile
HERE = pathlib.Path(__file__).resolve().parent.parent
FONT = (pathlib.Path('C:/Users/PC/Nokkomo-3D/shared/src/lilita-one-latin-400-normal.woff2')).as_uri()
FRED = (pathlib.Path('C:/Users/PC/Nokkomo-3D/shared/src/fredoka-latin-700-normal.woff2')).as_uri()
EXE = sorted(glob.glob(os.path.expanduser('~/.cache/hyperframes/chrome/**/chrome-headless-shell.exe'), recursive=True))[-1]
def shot(name, w, h, body, css=''):
    page = f'''<!doctype html><meta charset=utf-8><style>@font-face{{font-family:L;src:url("{FONT}")}}@font-face{{font-family:F;src:url("{FRED}")}}
*{{box-sizing:border-box}}html,body{{margin:0;width:{w}px;height:{h}px;overflow:hidden;font-family:F}}{css}</style>{body}'''
    out = HERE / 'tex' / name
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, 'c.html'); open(p, 'w', encoding='utf-8').write(page)
        subprocess.run([EXE, '--disable-gpu', '--hide-scrollbars', '--allow-file-access-from-files', f'--user-data-dir={d}/u', f'--window-size={w},{h}', '--virtual-time-budget=1500', f'--screenshot={out}', pathlib.Path(p).as_uri()], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print(name)
lines = lambda n, w=100, c='#9db4d8': ''.join(f'<i style="display:block;height:12px;margin:14px 0;border-radius:6px;background:{c};width:{[w, w*.92, w*.97, w*.6][k % 4]}%"></i>' for k in range(n))
# ---- laptop: 640x400
def screen(kind):
    if kind == 'c':
        return '''<div style="width:640px;height:400px;background:radial-gradient(circle at 50% 48%,#ffe9a8 0,#ffc233 26%,#8d35b8 62%,#33105c 100%);display:grid;place-items:center">
<svg width=330 height=300 viewBox="0 0 330 300"><circle cx=165 cy=150 r=140 fill="#fff"/><path d="M92 156 L146 210 L242 98" fill="none" stroke="#5b1a86" stroke-width=40 stroke-linecap=round stroke-linejoin=round /></svg></div>'''
    press = kind == 'b'
    btn = ('transform:translateY(12px);box-shadow:0 0 0 #a35a00,0 0 60px #ffd36b;background:#ffe08a' if press else 'box-shadow:0 14px 0 #a35a00,0 0 50px #ffb30066;background:#ffb81f')
    return f'''<div style="width:640px;height:400px;background:linear-gradient(#17307a,#0d1b52);padding:22px 34px;color:#fff;position:relative">
<div style="font:400 50px L;letter-spacing:.02em">LAST FINAL</div><div style="width:100%;height:26px;border-radius:13px;background:#0a1440;margin:12px 0 10px;overflow:hidden"><div style="width:99%;height:100%;background:linear-gradient(90deg,#5ad1ff,#8ff0d2)"></div></div>
{lines(3, 100, '#4d6cc4')}
<div style="position:absolute;left:110px;top:240px;width:420px;height:118px;border-radius:30px;{btn};color:#3b1360;font:400 76px/118px L;text-align:center;letter-spacing:.03em">SUBMIT</div>
<svg style="position:absolute;left:{470}px;top:{305 + (10 if press else 0)}px" width=70 height=90 viewBox="0 0 70 90"><path d="M6 4 L6 70 L23 55 L35 84 L48 78 L36 50 L60 50 Z" fill="#fff" stroke="#111" stroke-width=6 stroke-linejoin=round /></svg></div>'''
for k in 'abc': shot(f'screen_{k}.png', 640, 400, screen(k))
# ---- flashcards: 4 x 3 atlas of 256x170; last row = backs
cards = [('#e8483f', '?'), ('#2a9d8f', 'x²'), ('#7b2fbf', 'DNA'), ('#f0a202', 'π'), ('#2874d0', '√9'), ('#d6336c', 'A+'), ('#2a9d8f', 'H₂O'), ('#7b2fbf', '= 42')]
c = ''.join(f'<div style="background:#fffdf4;border-top:26px solid {a};display:grid;place-items:center;font:400 92px L;color:#22304f">{b}</div>' for a, b in cards)
c += '<div style="background:#f6efdc"></div>' * 4                    # backs: blank paper
shot('cards.png', 1024, 510, f'<div style="display:grid;grid-template-columns:repeat(4,256px);grid-auto-rows:170px">{c}</div>')
# ---- open book pages: left | right, 2 x 360x512
L = f'<div style="padding:34px 34px"><b style="font:400 44px L;color:#5b1a86">CHAPTER 9</b>{lines(5,100,"#a9a294")}<svg width=290 height=150 viewBox="0 0 290 150"><rect width=290 height=150 rx=14 fill="#f6d98a"/><path d="M20 130 C70 130 80 30 145 30 S220 130 270 130" fill=none stroke="#5b1a86" stroke-width=9 /></svg>{lines(4,100,"#a9a294")}</div>'
R = f'<div style="padding:34px 34px"><span style="background:#ffe45c;display:block">{lines(3,100,"#8f897d")}</span>{lines(3,100,"#a9a294")}<svg width=290 height=170 viewBox="0 0 290 170"><rect width=290 height=170 rx=14 fill="#cfe9e4"/><circle cx=90 cy=85 r=52 fill="#2a9d8f"/><circle cx=190 cy=85 r=52 fill="#e8483f" opacity=.85 /></svg>{lines(4,100,"#a9a294")}</div>'
shot('pages.png', 720, 512, f'<div style="display:grid;grid-template-columns:360px 360px;height:512px;background:#fbf5e4">{L}{R}</div>')
# ---- sticky notes 3 x 2 of 170
S = [('#ffe14d', 'DUE<br>11:59'), ('#ff8fc7', '1<br>MORE'), ('#7fe3d0', 'READ<br>CH. 9'), ('#ffb347', 'SLEEP<br>?'), ('#c7a2ff', 'DO<br>NOT<br>CRY'), ('#9fd8ff', 'LAST<br>ONE!')]
shot('stickies.png', 510, 340, '<div style="display:grid;grid-template-columns:repeat(3,170px);grid-auto-rows:170px">' + ''.join(f'<div style="background:linear-gradient({a},{a}),#000;display:grid;place-items:center;text-align:center;font:400 46px/1 L;color:#2b2344">{b}</div>' for a, b in S) + '</div>')
# ---- wall calendar, all days crossed but the last
days = ''.join(f'<div style="border:3px solid #cbbfe0;position:relative;font:400 26px L;padding:2px 6px;color:#46306b;{"background:#ffd34d" if d==19 else ""}">{d}' + ('' if d >= 19 else '<svg style="position:absolute;inset:0" width=100% height=100% viewBox="0 0 50 50"><path d="M9 9L41 41M41 9L9 41" stroke="#e8483f" stroke-width=7 stroke-linecap=round /></svg>') + '</div>' for d in range(1, 29))
shot('calendar.png', 420, 420, f'<div style="background:#fffaf0;height:420px"><div style="background:#7b2fbf;color:#fff;font:400 62px/84px L;text-align:center">FINALS</div><div style="display:grid;grid-template-columns:repeat(7,1fr);grid-auto-rows:76px;padding:12px">{days}</div></div>')
# ---- meshes with UVs
def obj(name, quads):
    with open(HERE / 'mesh' / name, 'w') as f:
        n = 0
        for pts, uvs in quads:
            for p in pts: f.write('v %.5f %.5f %.5f\n' % tuple(p))
            for t in uvs: f.write('vt %.5f %.5f\n' % tuple(t))
            f.write(f'f {n+1}/{n+1} {n+2}/{n+2} {n+3}/{n+3}\nf {n+1}/{n+1} {n+3}/{n+3} {n+4}/{n+4}\n'); n += 4
uvr = lambda u0, v0, u1, v1: [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
# flashcard lying flat, 0.8 x 0.53, front up, top edge toward +y. One file per front; back from the bottom row
w, h, t = .40, .265, .006
for k in range(8):
    c, r = k % 4, k // 4; e = .004
    fr = uvr(c/4+e, 1-(r+1)/3+e, (c+1)/4-e, 1-r/3-e); b = k % 4; bk = uvr(b/4+e, e, (b+1)/4-e, 1/3-e); ed = uvr(b/4+.02, .02, b/4+.03, .03)
    q = [([(-w,-h,t),(w,-h,t),(w,h,t),(-w,h,t)], fr), ([(w,-h,-t),(-w,-h,-t),(-w,h,-t),(w,h,-t)], bk)]
    ring = [(-w,-h),(w,-h),(w,h),(-w,h)]
    for i in range(4):
        a, bb = ring[i], ring[(i+1) % 4]; q.append(([(a[0],a[1],-t),(bb[0],bb[1],-t),(bb[0],bb[1],t),(a[0],a[1],t)], ed))
    obj(f'card{k}.obj', q)
# unit picture, facing -Y, 1 wide 1 high, centred
obj('pic.obj', [([(-.5,0,-.5),(.5,0,-.5),(.5,0,.5),(-.5,0,.5)], uvr(0,0,1,1))])
# book page faces: unit page x 0..1, y -.5...5 facing +z ; left and right half of the picture
obj('pageR.obj', [([(0,-.5,0),(1,-.5,0),(1,.5,0),(0,.5,0)], uvr(.5,0,1,1))])
obj('pageL.obj', [([(0,.5,0),(1,.5,0),(1,-.5,0),(0,-.5,0)], uvr(.5,1,0,0))])
# sticky notes: flat with a curled lower edge, facing -Y, .5 x .5, top edge at z=.25
for k in range(6):
    c, r = k % 3, k // 3; u0, u1 = c/3+.004, (c+1)/3-.004; vt, vb = 1-r/2-.004, 1-(r+1)/2+.004; q = []; N = 6
    P = lambda s: (-.10*max(0, s-.45)**2*2.2-.004, .25-.5*s)
    for i in range(N):
        s0, s1 = i/N, (i+1)/N; (ya, za), (yb, zb) = P(s0), P(s1)
        va, vb_ = vt+(vb-vt)*s0, vt+(vb-vt)*s1
        q.append(([(-.25,yb,zb),(.25,yb,zb),(.25,ya,za),(-.25,ya,za)], [(u0,vb_),(u1,vb_),(u1,va),(u0,va)]))
        e = .012; q.append(([(.25,yb+.006,zb),(-.25,yb+.006,zb),(-.25,ya+.006,za),(.25,ya+.006,za)], [(u0+e,vt-e),(u0+2*e,vt-e),(u0+2*e,vt-2*e),(u0+e,vt-2*e)]))
    obj(f'sticky{k}.obj', q)
# ---- book spines (5 rows) and front covers (5 columns), one 1280 x 1000 picture; colours match the cloth in scene.pipe
BK = [('CALCULUS', (26,61,158), '<path d="M22 118 C52 118 52 22 82 22 S110 118 140 22" fill=none stroke="#ffe9b0" stroke-width=13 stroke-linecap=round />'),
      ('BIOLOGY', (13,140,133), '<path d="M80 130 C10 100 20 30 130 14 C140 110 110 130 80 130 M30 140 L95 60" fill=none stroke="#ffe9b0" stroke-width=12 stroke-linecap=round stroke-linejoin=round />'),
      ('HISTORY', (224,69,51), '<path d="M14 58 L80 16 L146 58 Z M32 66 V122 M64 66 V122 M96 66 V122 M128 66 V122 M14 134 H146" fill=none stroke="#ffe9b0" stroke-width=12 stroke-linecap=round stroke-linejoin=round />'),
      ('PHYSICS', (107,43,173), '<g fill=none stroke="#ffe9b0" stroke-width=9><ellipse cx=80 cy=75 rx=68 ry=25 /><ellipse cx=80 cy=75 rx=68 ry=25 transform="rotate(60 80 75)"/><ellipse cx=80 cy=75 rx=68 ry=25 transform="rotate(120 80 75)"/></g><circle cx=80 cy=75 r=12 fill="#ffe9b0"/>'),
      ('POETRY', (250,173,26), '<path d="M130 12 C60 20 30 70 28 134 C90 120 130 90 130 12 M28 134 L92 62" fill=none stroke="#5b1a86" stroke-width=11 stroke-linecap=round stroke-linejoin=round />')]
ink = lambda i: '#4a1470' if i == 4 else '#ffe9b0'
bar = lambda i: f'<i style="width:12px;height:100px;background:{ink(i)}"></i>'
sp = ''.join(f'<div style="height:100px;background:rgb{k};display:flex;align-items:center;justify-content:space-between;padding:0 60px;font:400 82px/100px L;letter-spacing:.06em;color:{ink(i)}">{bar(i)}<span>{n}</span>{bar(i)}</div>' for i, (n, k, g) in enumerate(BK))
cv = ''.join(f'<div style="background:rgb{k};height:500px;padding:22px"><div style="border:6px solid {ink(i)};border-radius:14px;height:456px;display:flex;flex-direction:column;align-items:center;justify-content:space-evenly;font:400 44px L;color:{ink(i)}"><span>{n}</span><svg width=150 height=142 viewBox="0 0 160 150">{g}</svg></div></div>' for i, (n, k, g) in enumerate(BK))
shot('books.png', 1280, 1000, sp + f'<div style="display:grid;grid-template-columns:repeat(5,256px)">{cv}</div>')
import math
for i in range(5):
    v1, v0 = 1-(i*100+2)/1000, 1-(i*100+98)/1000; q = []; N = 10; e = 1.02     # unit spine: long side y, thickness z = 1, bulges toward -x; reads from +y to -y with +z up
    F = lambda f: (-.25*math.cos(f)*e-.004, .5*math.sin(f)*.985)
    for k in range(N):
        f0, f1 = -math.pi/2+math.pi*k/N, -math.pi/2+math.pi*(k+1)/N; (xa, za), (xb, zb) = F(f0), F(f1); ya, yb = v0+(v1-v0)*(za/.985+.5), v0+(v1-v0)*(zb/.985+.5)
        q.append(([(xa,.5,za),(xa,-.5,za),(xb,-.5,zb),(xb,.5,zb)], [(0,ya),(1,ya),(1,yb),(0,yb)]))
    obj(f'spine{i}.obj', q)
    obj(f'cover{i}.obj', [([(0,-.5,0),(1,-.5,0),(1,.5,0),(0,.5,0)], uvr(i/5+.001, .001, (i+1)/5-.001, .499))])
print('meshes ok')
