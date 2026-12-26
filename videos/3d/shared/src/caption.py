"""caption(text, out_png): the house caption (.cap.dark: white Lilita One, navy shadow) on a transparent 1080x1920 PNG."""
import glob, html, os, pathlib, subprocess, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
def caption(text, out, size=100, top=320, width=980):
    if top < 300: raise SystemExit('caption top must be 300 or lower down the frame (brand rule)')
    exe = sorted(glob.glob(os.path.expanduser('~/.cache/hyperframes/chrome/**/chrome-headless-shell.exe'), recursive=True))[-1]
    font = pathlib.Path(HERE, 'lilita-one-latin-400-normal.woff2').as_uri()
    page = f'''<!doctype html><meta charset=utf-8><style>@font-face{{font-family:L;src:url("{font}")}}
html,body{{margin:0;width:1080px;height:1920px;background:transparent;overflow:hidden}}
.c{{position:absolute;left:{(1080-width)//2}px;width:{width}px;top:{top}px;text-align:center;font:400 {size}px/1.0 L;letter-spacing:.01em;color:#fff;text-wrap:balance;
text-shadow:0 8px 0 #0d2b4f,5px 5px 0 #0d2b4f,-5px 5px 0 #0d2b4f,5px -3px 0 #0d2b4f,-5px -3px 0 #0d2b4f,0 16px 24px rgba(0,0,0,.45)}}</style><div class=c>{html.escape(text).replace(chr(10),"<br>")}</div>'''
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, 'c.html'); open(p, 'w', encoding='utf-8').write(page)
        subprocess.run([exe, '--disable-gpu', '--hide-scrollbars', '--allow-file-access-from-files', f'--user-data-dir={d}/u', '--default-background-color=00000000', '--window-size=1080,1920', '--virtual-time-budget=2000',
                        f'--screenshot={os.path.abspath(out)}', pathlib.Path(p).as_uri()], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    if not os.path.exists(out): raise SystemExit('caption render failed')
if __name__ == '__main__':
    import sys; caption(sys.argv[1], sys.argv[2], *(int(a) for a in sys.argv[3:4]))
