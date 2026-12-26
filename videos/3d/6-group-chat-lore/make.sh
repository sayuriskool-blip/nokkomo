#!/usr/bin/env bash
# make.sh [publish]: writes work/new.mp4; only with "publish" it also replaces the preview and the sheet.
# frames that exist (work/frames/f_0000..0239.png) + sound + caption -> previews/6-group-chat-lore-preview.mp4 and -sheet.png. Missing frames are filled with the one before.
cd "$(dirname "$0")"; K=/c/Users/PC/Nokkomo-3D/shared; O=../previews/6-group-chat-lore; F=work/film; rm -rf $F; mkdir -p $F; last=""; miss=0
for k in $(seq 0 239); do n=$(printf %04d $k); f=work/frames/f_$n.png; [ -f $f ] && last=$f || miss=$((miss+1)); [ -n "$last" ] && ln $last $F/f_$n.png 2>/dev/null; done; echo "missing frames: $miss"
node src/audio.mjs && python $K/finish.py --frames "$F/f_%04d.png" --caption "me telling the group chat lore in person:" --audio work/mix.wav --out work/new.mp4 || exit 1
[ "$1" = publish ] && { cp work/new.mp4 $O-preview.mp4; python $K/sheet.py $O-preview.mp4 $O-sheet.png 0.5,1.25,2.96,3.67,4.85,5.8,7.0,9.1; echo PUBLISHED; }; rm -rf $F
