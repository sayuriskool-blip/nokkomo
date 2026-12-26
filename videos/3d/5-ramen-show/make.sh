#!/usr/bin/env bash
# make.sh : frames in work/shots (pose_0000..0119.png, 12 a second) -> grade -> sound -> caption -> ../previews/5-ramen-show-preview.mp4 and -sheet.png
export PATH="$HOME/.local/bin:$PATH"; cd /c/Users/PC/Nokkomo-3D/5-ramen-show; O=${O:-../previews/5-ramen-show}          # O=work/cand bash make.sh : a candidate next to the published film
c=$(ls work/shots/pose_*.png | wc -l); [ "$c" = 120 ] || { echo "only $c of 120 poses"; exit 1; }
[ "$1" = nosound ] || node make-audio.mjs || exit 1
ffmpeg -v error -y -framerate 12 -i work/shots/pose_%04d.png -vf "lut3d=../shared-noki/grade.cube,fps=24" -frames:v 240 -c:v ffv1 work/all.mkv || exit 1
python ../shared/finish.py --frames work/all.mkv --caption "me narrating my 1am ramen like a cooking show:" --audio mix.wav --out work/new.mp4 || exit 1
ffmpeg -v error -y -i work/new.mp4 -i mix.wav -map 0:v -map 1:a -c:v copy -af volume=-2.5dB -c:a aac -b:a 256k -ar 48000 -shortest -movflags +faststart work/new2.mp4 || exit 1       # AAC overshoots: leave headroom
rm work/new.mp4; mv work/new2.mp4 $O-preview.mp4 && python ../shared/sheet.py $O-preview.mp4 $O-sheet.png 0.1,1.3,1.95,3.1,4.6,5.6,7.1,8.7
