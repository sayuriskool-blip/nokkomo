# Shared kit for the three Noki videos (read only for the video agents: copy, don't edit)

Folder `C:\Users\PC\Nokkomo-3D\shared-noki\`. The general tools (captions, contact sheet, sound, Bob lessons) are in `..\shared\README.md`; read that first. Git Bash, `export PATH="$HOME/.local/bin:$PATH"`.

| File | What it is |
|---|---|
| `noki.pipe` | **The rig.** `noki(...)`, walk cycle, `noki_pt(...)`, `bottle(...)`, `mint(...)`, `ink(...)`. Put it in front of your scene: `cat noki.pipe scene.pipe > full.pipe` |
| `mesh/`, `mesh/lo/` | Noki's meshes and painted textures (`lo_=1`, the default, uses the light ones) |
| `bottle-body-watermelon.obj`, `label-watermelon.png`, `lo/` | The Watermelon bottle, made like the other three. `bottle("watermelon")` loads it |
| `grade.cube` | The colour grade of the approved stills. Movie Fur and Clay look flat and grey without it |
| `toon.sh`, `ink_seq.py` | Comic 3D for a whole sequence: three passes, then ink. No flicker |
| `voice.mjs` | Noki's voice, synthesised: `WAIT()`, `chatter(n,{up,seed})`, `say([["w","aaei",.9,.8,1.1]])`, `dry()`, `gasp()`, `laugh()`; `.marks` gives the start of each syllable, so the beak opens on the sound. Nobody has listened to it yet: keep it under the effects, and mix it a little lower than you think |
| `src/test-clip.pipe` | Working example: waddle, anticipation, shout, laugh (4 s). **Read it before you animate** |
| `src/poses.pipe`, `src/studio.pipe`, `src/toon-studio.pipe` | The eight poses of `previews\noki-pose-sheet.png` and the approved studio light |

## Start (Movie Fur or Clay)
```
look_ = ...   # do NOT edit noki.pipe; set these on the command line:  --set 'look_="clay"' --set furd=0.4 --set lo_=1
```
`scene.pipe` (your file, goes after noki.pipe):
```
t0 = 0
n = 240
w_ = 540
spp_ = 16
st_ = 0                                   # 1: stills mode, see below
_tl = [0, 1.2, 2.4, 3.6, 4.8, 6.0, 7.5, 9.0]
render(size=(w_, w_*16/9), spp=spp_, frames=n, fps=24, bounces=6, ground=false, tonemap=agx, exposure=0.45)
T = _tl[frame % 8] if st_ else t0 + t     # drive EVERYTHING with T
me = noki(at=(0,0,0), head=(0, 6*sin(T*3), 0), gape=keys(T, [(0,0),(0.4,1,"out")]))
```
```bash
R="bash /c/Users/PC/Nokkomo-3D/tools/gpu-render.sh --gpu"
cat ../shared-noki/noki.pipe scene.pipe > full.pipe && bob eval -q full.pipe                       # checks the script in half a second
$R --set st_=1 --set n=8 --set furd=0.3 --set spp_=8 --out work/s.png full.pipe                     # 8 stills in ONE queue slot: s_0000.png ...
ffmpeg -v error -y -i work/s_%04d.png -vf "lut3d=../shared-noki/grade.cube,scale=360:-1,tile=4x2" -frames:v 1 work/s.jpg
$R --set t0=0 --set n=120 --set furd=0.4 --out work/a.y4m full.pipe                                 # moving preview, two halves side by side
ffmpeg -v error -y -f concat -safe 0 -i work/l.txt -vf lut3d=../shared-noki/grade.cube -c:v ffv1 work/all.mkv   # grade BEFORE finish.py, so the caption stays white
python ../shared/finish.py --frames work/all.mkv --caption "..." --audio mix.wav --out ../previews/N-slug-preview.mp4
```
The GPU queue is shared by six agents and is not first come, first served: ask for many frames in one call, not for many calls. Run long renders in the background with a log.
**Clay in stop motion:** `T = floor((t0 + t)*12)/12`, so that each pose stays two frames; the camera too, or let it glide on `t0 + t` if that looks better.

## noki(...)  — every argument has a rest value
Units: metres, Noki is 0.32 tall, feet on z=0, faces -Y at yaw 0. "l" is Noki's own left = +x = the right side of the picture from the front.
| Argument | Meaning |
|---|---|
| `at=(x,y,z)`, `yaw`, `roll`, `pitch`, `size` | place; yaw 90 faces +X; roll/pitch tip the whole body with its feet |
| `squash` | 1 none, 0.8 squashed (anticipation, landing), 1.15 stretched (jump, shout). Keeps the volume |
| `lean`, `bend` | (forward, side, twist) degrees from the hips / from the chest. Up to about 14 |
| `head` | (nod, tilt, turn): + looks down / drops to +x / looks to +x. Turn up to 40, nod -20..20 |
| `wing_l`, `wing_r` | (up, forward, twist): up 0 hangs, 34 rest, 90 straight out, 122 the approved wave with twist -68, 165 overhead |
| `tip_l`, `tip_r` | the flipper tip lags: + hangs behind a rising flipper. 10 to 25 |
| `foot_l`, `foot_r` | (dx, dy, dz, pitch) from the rest place |
| `gape` | beak: 0 shut, 0.35 talk, 0.7 laugh, 1.15 full shout; `beakw` 1.1 wider, 0.6 a small "o" |
| `tongue`, `dry` | tongue 0..1 hanging out; `dry=1` cracked and pale |
| `gaze=(x,z)` | -1..1. The eyes are all black, so it moves eye and sparkles a little: turn the head as well |
| `wide`, `lid`, `lidtilt`, `low` | eye size 1.1 startled; upper lid 0..1 (0.5 droopy, 1 shut); lidtilt + sad, - cross; lower lid |
| `eyes` | 0 normal, 1 happy arcs (laugh), 2 squint > < |
| `hair=(fwd, side)` | the two strands lag behind the head: 10 to 25 degrees |
| `obj`, `line`, `nm` | comic: object number and line weight; `nm`: part names, needed when there are several Nokis |

Faces: **dry mouth** `lid=0.52, lidtilt=9, gape=0.6, tongue=1, dry=1, head=(3,7,0), bend=(8,0,0), wing_l=(16,8,0), wing_r=(16,8,0), hair=(18,10)`. **Laugh** `eyes=1, gape=0.7, head=(-8,8,-6)`. **Shout** `gape=1.15, beakw=1.1, head=(-10,0,0), bend=(-6,0,0), wing_l=(62,-22,0), wing_r=(62,-22,0), squash=1.05`. **Blink** `lid=keys(T,[(1,0),(1.06,1),(1.1,1),(1.2,0)])`; blink when the head turns and every 2 to 3 s.

## Walk
`_ph` = cycles (two steps each) as a function of T, about 2 a second for a hurried waddle:
```
me = noki(at=(0, 1 - walk_m(_ph), 0), foot_l=wfoot_l(_ph), foot_r=wfoot_r(_ph), lean=wlean(_ph), head=whead(_ph), squash=wsquash(_ph), wing_l=wwing_l(_ph), wing_r=wwing_r(_ph), hair=whair(_ph))
```
`walk_m(_ph)` is the distance at which planted feet do not slide (0.134 m a cycle at `size=1`; pass a larger `S=0.1` to all three of walk_m, wfoot_l and wfoot_r for longer steps, and multiply by `size`). For another direction move along `(sin(yaw), -cos(yaw))`. Blend walk and acting with `lerp` as `test-clip.pipe` does. For a flat-out run raise `wlean(_ph, 13, 14)` and `wwing_l(_ph, 80, 25)`.

## Bottle, mint, attaching things
`bottle("watermelon"|"lemon"|"strawberry"|"passionfruit", at=, yaw=, tilt=(fwd,side), size=0.2, open=0..115)`, `mint(at=, turn=(x,y,z), size=0.035)`, `mintmat(shape)` for many mints. All follow `look_`. Pure white is built in; keep the label within 50 degrees of the camera.
`noki_pt("mouth"|"beak"|"tip_l"|"tip_r"|"top"|"belly", <the same arguments as noki>)` gives that point in the scene: aim the mint at `"mouth"`, puff dust from `"beak"`.

## Comic 3D
Every visible thing must be made with `ink(part, colour, obj, part=1, line=1)`: colour is flat sRGB, `obj` 0..30 (another number = thick line between them), `part` 0..30 (another number = thin line; **30 = no light and shade**, for glows and lettering), `line` 0..2 the weight (0 none; make it smaller for far things, 0.4 for a Noki a quarter as large). Numbers repeat freely as long as two neighbours differ. Noki uses parts 1 to 11.
```
render(size=(w_, w_*16/9), spp=spp_, frames=n, fps=24, bounces=(6 if pass_ == "light" else 1), ground=false, tonemap=none, exposure=0, bloom=0, denoise=(pass_ == "light"))
_on = 1 if pass_ == "light" else 0          # lamps only in the light pass: power=20*_on + 0.0001, world(strength=0.25*_on)
```
`bash ../shared-noki/toon.sh full.pipe work/cut1 540 --set 'look_="toon"' --set t0=0 --set n=60` writes `work/cut1/ink_0000.png ...` (it uses all three queue slots for a moment). Then `finish.py --frames work/cut1/ink_%04d.png`. No grade.cube here.
Light pass: aim for grey values above 0.47 where a thing should be lit and below 0.31 for deep shadow (`INK="--key .5 --core .33"` moves the two). A picture as texture (posters, small living panels): `mat(color=(0,0,0), texture="x.png", emissive=(1,1,1), emission=1, roughness=1, ior=1)` in the "col" pass and `ink()` in the others.

## Speed (RTX 4090, measured)
| What | Size, samples | Time per frame (GPU shared with the other team) |
|---|---|---|
| Fur, moving preview | 540x960, 16 spp, `furd=0.4`, `lo_=1` | about 3.9 s |
| Fur, quick still | 540x675, 16 spp, `furd=0.35` | about 2.3 s |
| Fur, full quality, studio only | 1080x1920, 40 spp, `furd=1`, `lo_=0` | 38 s (28 s tracing, 5 s building, rest loading) |
| Clay | 540x675, 128 spp | about 1.5 s |
| Comic | 540x960, three passes + ink | about 2 to 3 s |

A full set (snow, street, crowd of props) costs more than these studio numbers. Measure your own scene.

## What we learned
- **Fur sticks only because the mesh never changes**: `bind()` bends the same mesh in every frame, and `noki()` does it for you. Never load another mesh per frame for a furry thing, never `scale()` or `bisect()` it before `fur()`.
- Bob's own weights let the head turn drag the belly along. The extra bones `sf`, `cf`, `hf` in the rig stop that: keep them.
- A line that starts with `+` is a new statement in Bob: long expressions need brackets around everything. A list of parts shows only its last one unless each is an `inst(..., name=)`.
- No white leaks on the back any more, and no notch in the beak; eyes have soft round reflections (roughness 0.33). Shiny square lamps close to the face still show in them: use lamps of `size` 0.5 or more, or put them higher.
- Never cover the two hair strands, never add a hat. Never let a squash stay below 0.75: the face stops reading as Noki.
