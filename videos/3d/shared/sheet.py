"""Contact sheet with timestamps: python sheet.py in.mp4 out.png 0,1.2,2.8,4,5.5,7,8.6,9.9 [columns=4]"""
import glob, os, pathlib, subprocess, sys, tempfile
src, out, times = sys.argv[1], sys.argv[2], [float(x) for x in sys.argv[3].split(',')]
cols = int(sys.argv[4]) if len(sys.argv) > 4 else 4
exe = sorted(glob.glob(os.path.expanduser('~/.cache/hyperframes/chrome/**/chrome-headless-shell.exe'), recursive=True))[-1]
w, h = map(int, subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', src]).decode().strip().strip(',').split(',')[:2])
W, G = 400, 12; H = round(W * h / w); rows = -(-len(times) // cols)
with tempfile.TemporaryDirectory() as d:
    c = ''
    for i, t in enumerate(times):
        p = os.path.join(d, f'{i}.png'); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{t:.3f}', '-i', src, '-frames:v', '1', p], check=True)
        if not os.path.exists(p): sys.exit(f'no frame at {t} s (past the end?)')
        c += f'<figure><img src="{pathlib.Path(p).as_uri()}"><b>{t:.1f} s</b></figure>'
    q = os.path.join(d, 's.html'); open(q, 'w', encoding='utf-8').write(f'<style>body{{margin:0;padding:{G}px;background:#14181f;display:grid;grid-template-columns:repeat({cols},{W}px);gap:{G}px}}figure{{margin:0;position:relative;height:{H}px}}img{{width:{W}px;height:{H}px;display:block}}b{{position:absolute;left:10px;bottom:10px;font:700 22px Arial;color:#fff;background:#000b;padding:4px 10px;border-radius:6px}}</style>{c}')
    subprocess.run([exe, '--disable-gpu', '--hide-scrollbars', '--allow-file-access-from-files', f'--user-data-dir={d}/u', f'--window-size={cols*(W+G)+G},{rows*(H+G)+G}', f'--screenshot={os.path.abspath(out)}', pathlib.Path(q).as_uri()], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
print('wrote', out)
