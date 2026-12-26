"""Rendered frames + caption + audio -> preview MP4 (540x960 or whatever size the frames are, H.264 yuv420p + AAC).
python finish.py --frames scene.y4m|dir/f_%04d.png --caption "text:" --audio mix.wav --out out.mp4 [--fps 24] [--cap 0-99] [--cap-size 100]
--cap a-b[,c-d]: seconds during which the caption shows (default: always; it must be on at frame 0 and at the last frame for the loop).
Prints size, length, audio level and how well the last frame matches the first."""
import argparse, os, re, subprocess, sys, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'src'))
from caption import caption
ap = argparse.ArgumentParser()
for a in ('frames', 'caption', 'audio', 'out'): ap.add_argument('--' + a, required=True)
ap.add_argument('--fps', type=int, default=24); ap.add_argument('--cap', default=''); ap.add_argument('--cap-size', type=int, default=100); ap.add_argument('--crf', type=int, default=17)
a = ap.parse_args()
probe = lambda f, e, s='v:0': subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', s, '-show_entries', e, '-of', 'csv=p=0', f]).decode().split()[0].strip(',')
src = (['-framerate', str(a.fps)] if '%' in a.frames else []) + ['-i', a.frames]
w, h = map(int, probe(a.frames if '%' not in a.frames else a.frames % 0, 'stream=width,height').split(',')[:2])
with tempfile.TemporaryDirectory() as d:
    png = os.path.join(d, 'cap.png'); caption(a.caption, png, size=a.cap_size)
    en = '+'.join('between(t,%s,%s)' % tuple(r.split('-')) for r in a.cap.split(',') if r)
    f = f'[1]scale={w}:{h}:flags=area[c];[0][c]overlay=0:0:format=auto' + (f":enable='{en}'" if en else '') + ',scale=out_range=tv:out_color_matrix=bt709,format=yuv420p[v]'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *src, '-loop', '1', '-i', png, '-i', a.audio, '-filter_complex', f.replace('overlay=0:0', 'overlay=0:0:shortest=1'), '-map', '[v]', '-map', '2:a', '-af', 'volume=-1.5dB,alimiter=limit=0.84:level=false',
                    '-r', str(a.fps), '-c:v', 'libx264', '-color_range', 'tv', '-preset', 'slow', '-crf', str(a.crf), '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-shortest', '-movflags', '+faststart', a.out], check=True)
    print(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'stream=codec_name,width,height,pix_fmt,r_frame_rate,nb_frames,channels:format=duration', '-of', 'compact', a.out]).decode().strip())
    vol = subprocess.run(['ffmpeg', '-hide_banner', '-i', a.out, '-af', 'volumedetect', '-vn', '-f', 'null', '-'], capture_output=True, text=True).stderr
    print('audio', ' '.join(re.findall(r'(?:mean|max)_volume: \S+ dB', vol)))
    n = int(probe(a.out, 'stream=nb_frames'))
    for k, x in ((0, 'a'), (n - 1, 'b')): subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', a.out, '-vf', f'select=eq(n\\,{k})', '-frames:v', '1', os.path.join(d, x + '.png')], check=True)
    s = subprocess.run(['ffmpeg', '-hide_banner', '-i', os.path.join(d, 'a.png'), '-i', os.path.join(d, 'b.png'), '-lavfi', 'ssim', '-f', 'null', '-'], capture_output=True, text=True).stderr
    v = float(re.findall(r'All:([\d.]+)', s)[-1]); print(f'loop: first/last frame SSIM {v:.3f}', 'ok' if v > .95 else 'MISMATCH: the Reel will jump (needs > 0.95)')
