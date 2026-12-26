#!/usr/bin/env bash
# frames in work/shots + sound -> previews/4-last-bus-preview.mp4 and the contact sheet. make.sh [out.mp4]
cd /c/Users/PC/Nokkomo-3D/4-last-bus; O=${1:-../previews/4-last-bus-preview.mp4}; SH=${2:-../previews/4-last-bus-sheet.png}
node make-sound.mjs > work/sound.log && tail -1 work/sound.log
: > work/list.txt
for x in s1:27 s2:23 s3a:50 s3b:55 s4a:29 s4b:29 s5:27; do p=${x%:*}; for ((i=0;i<${x#*:};i++)); do printf "file 'C:/Users/PC/Nokkomo-3D/4-last-bus/work/shots/%s_%04d.png'\nduration 0.0416667\n" $p $i >> work/list.txt; done; done
mkdir -p work/graded
ffmpeg -v error -y -f concat -safe 0 -i work/list.txt -vf lut3d=../shared-noki/grade.cube -fps_mode passthrough -start_number 0 work/graded/f_%04d.png
cp work/graded/f_0000.png work/graded/f_0239.png       # story time 10 = story time 0: the same picture, without the noise of a second render
N=$(ls work/graded | wc -l); [ $N = 240 ] || { echo "only $N frames"; exit 1; }
python ../shared/finish.py --frames work/graded/f_%04d.png --caption 'me yelling "WAIT" at the last bus of the night:' --audio work/mix.wav --out work/new.mp4 || exit 1
[ -s work/new.mp4 ] && cp work/new.mp4 "$O"
python ../shared/sheet.py "$O" "$SH" 0,1.5,2.8,4.0,5.0,6.09,7.5,8.65
