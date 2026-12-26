# all eight poses in one queue slot:  poses-seq.sh OUT.png furd spp [--set ...]
cd /c/Users/PC/Nokkomo-3D/shared-noki; o=$1; f=$2; s=$3; shift 3
(cat noki.pipe; sed 's/^k_ = 0/k_ = frame/' src/poses.pipe; sed 's/^render(/render(frames=8, /' src/studio.pipe) > build/ps.pipe
bash /c/Users/PC/Nokkomo-3D/tools/gpu-render.sh --gpu --set furd=$f --set spp_=$s "$@" --out build/ps.png build/ps.pipe | grep -iE 'error'
ffmpeg -v error -y -i build/ps_%04d.png -vf "lut3d=grade.cube,tile=4x2:padding=8:color=0x182848" -frames:v 1 "$o"
