#!/usr/bin/env bash
# src/pieces.sh A-B [A-B ...] : renders these frames (24 fps, B not included) at 540x960 -> work/frames/f_####.png. Detached:  nohup bash src/pieces.sh 0-40 40-80 > work/r.log 2>&1 &
cd "$(dirname "$0")/.."; mkdir -p work/frames work/shots; ID=$(date +%s)$$; cp full.pipe work/shots/$ID.pipe
for r in "$@"; do a=${r%-*}; b=${r#*-}; d=work/shots/$a; rm -rf $d; s=$(date +%s)
  bash src/toon6.sh work/shots/$ID.pipe $d 540 --set t0=$(python -c "print($a/24)") --set n=$((b-a)) || { echo "FAILED $r"; grep -hi error $d/*.log | head -3; continue; }
  k=$a; for f in $(ls $d/ink_*.png); do cp $f work/frames/$(printf f_%04d.png $k); k=$((k+1)); done; rm -f $d/ids_*.png $d/col_*.png $d/light_*.png
  echo "done $r: $(( $(date +%s)-s )) s"; done; rm -f work/shots/$ID.pipe; echo ALL DONE
