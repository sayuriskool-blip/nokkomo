#!/usr/bin/env bash
# r.sh FIRST COUNT [width=540] [spp=24] : renders poses FIRST..FIRST+COUNT-1 on the GPU (queue) into work/shots/pose_####.png; old frames are replaced only when the new ones are finished
export PATH="$HOME/.local/bin:$PATH"; cd /c/Users/PC/Nokkomo-3D/5-ramen-show; a=$1; n=$2; id=$1_$$; d=work/_r$id; mkdir -p $d work/shots
cat ../shared-noki/noki.pipe props.pipe data.pipe scene.pipe > work/_r$id.pipe
bash ../tools/gpu-render.sh --gpu --set 'look_="clay"' --set st_=2 --set p0_=$a --set n=$n --set w_=${3:-540} --set spp_=${4:-24} --out $d/s.png work/_r$id.pipe || { echo FAILED $a; exit 1; }
[ $n = 1 ] && [ -f $d/s.png ] && mv $d/s.png $d/s_0000.png
for ((i=0;i<n;i++)); do mv $d/s_$(printf %04d $i).png work/shots/pose_$(printf %04d $((a+i))).png || echo MISSING $((a+i)); done; rm -rf $d work/_r$id.pipe; echo "DONE $a $n"
