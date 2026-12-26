# Shared kit for the three Nokkomo 3D previews (read only for the video agents: copy, don't edit)

Folder: `C:\Users\PC\Nokkomo-3D\shared\`. Work in Git Bash; first `export PATH="$HOME/.local/bin:$PATH"`.

| File | What it is |
|---|---|
| `template.pipe` | **Start here.** Working scene: bottle with opening lid, white mint, time control, floor, lights, camera |
| `bottle-body-<lemon\|strawberry\|passionfruit>.obj`, `-inner`, `-collar`, `-lid` | The bottle, 1.0 high, base on z=0, **front faces -Y**, side tab on the left. Real label artwork on it by UVs |
| `lo/` | Same bottle, 1/3 of the triangles + half-size labels: **3x faster per frame**, looks the same up to about 540 px wide. Use for previews; full set for the 1080x1920 test |
| `label-<flavour>.png` | Untouched artwork cropped from the brand's own banner. Never edit |
| `noki/noki-<front\|wave\|laugh\|surprised\|dry-mouth\|side\|three-quarter>.png/.obj` | Kit art as a flat cut-out card, 1.0 high: `load(".obj") \| mat("n", texture=".png", roughness=1)`. Optional; the only Noki allowed. `src/cutout.py pic.png out.obj` cuts other pictures (Bob ignores PNG transparency, so a plain card shows a white box) |
| `finish.py` | frames + caption + audio -> MP4, then prints size, length, loudness and the first/last-frame match |
| `sheet.py` | contact sheet with timestamps |
| `sound.mjs` | sound kit: all of the Nokkomo ASMR kit plus boom, rumble, whoosh, clank, steam, water, file() |
| `stills/` | the checked reference stills |

## Bottle numbers (height = 1)
Widest radius 0.293 (z 0.2), neck radius 0.247, label from z 0 to 0.72, lid hinge at `(0, 0.2474, 0.8137)` at the back, opening radius 0.153 at z 0.81 (a real hole into a hollow white inside, radius about 0.27).
Lid: `rot(-angle,0,0,origin=(0,0.2474,0.8137))` before you place the bottle; 0 shut, 115 open.
Keep the camera within about 50 degrees of the front when the label matters; the back only repeats dots (no artwork of the real back exists here). To turn a bottle with everything on it: `rot(0,0,deg)`, then move. Never `scale(-1,...)` or mirror it.

## Render
```bash
R="bash /c/Users/PC/Nokkomo-3D/tools/gpu-render.sh"          # always this, never bob-gpu directly
$R --set t0=4.2 --set n=1 --out s42.png scene.pipe            # one still at 4.2 s (about 1 s)
$R --set t0=0 --set n=120 --out a.y4m scene.pipe              # first half   } 2 chunks side by side is fine,
$R --set t0=5 --set n=120 --out b.y4m scene.pipe              # second half  } 3 slots are shared by 3 agents
printf "file 'a.y4m'\nfile 'b.y4m'\n" > l.txt; ffmpeg -v error -y -f concat -safe 0 -i l.txt -c copy all.y4m
$R --set w_=1080 --set spp_=256 --set n=1 --set t0=4.2 --out full.png scene.pipe   # the 1080x1920 timing frame
K=/c/Users/PC/Nokkomo-3D/shared
python $K/finish.py --frames all.y4m --caption "the caption:" --audio mix.wav --out ../previews/N-slug-preview.mp4
python $K/sheet.py ../previews/N-slug-preview.mp4 ../previews/N-slug-sheet.png 0,1.2,2.6,4,5.5,7,8.6,9.9
```
Delete the y4m files when done (a 10 s one is about 190 MB). Long renders: run them in the background with a log file, or keep each chunk under 10 minutes.
The caption: white Lilita One with navy shadow, top at y 320 of 1920, 3 lines at most; it covers **y 320 to 640** (of 1920), x 90 to 990. Keep the hero object out of there and out of the bottom fifth (below y 1536).
In 540x960: caption band y 160 to 320, action zone y 330 to 765.

## Sound
```js
import * as A from "file:///C:/Users/PC/Nokkomo-3D/shared/sound.mjs";   // node make-audio.mjs
const tr = A.track(10);                                                  // seconds
A.mix(tr, A.boom(), 3.25, 0.9, 0);                                       // clip, time, volume, pan -1..1
A.mix(tr, A.file("audio/music-present.wav", { len: 9 }), 0, 0.12);       // repo beds are 9 s; or A.pad(10,[45,52,57,64])
A.writeWav("C:/Users/PC/Nokkomo-3D/N-slug/mix.wav", tr);
```
Put the event times in one place and use the same numbers in the `.pipe` keys, so a hit lands on its frame. Every visible hit gets its own sound; vary pitch and volume with `A.rr(a,b)`. End quietly so the loop has no click.

## What we learned about Bob on this PC
- **Frame time is mostly script and scene building, not tracing.** 540x960 at 16 spp: tracing 0.03 s. Costs per frame: full bottle 0.33 s, `lo/` bottle 0.1 s, 1 million triangles (2000 mints of 512) about 1 s. So more samples are nearly free (64 spp costs little more than 16); triangles and big textures are what cost.
- **`shutter=` (motion blur) reruns the script 8 times per frame**: 4x slower. Leave it off in previews.
- **Every moving thing must be driven by `T`** (template). `rand(i, seed=)` is fixed per index, so scattered things stay put between frames.
- **`ground=true` puts the ground under the lowest part.** Something hidden at z=-50 drops the floor with it. Use `ground=false` and your own floor; hide things far overhead.
- **Copies are tinted at random** when there are 3 or more: mints turn beige. Always `vary=0, wear=0` on mints.
- `tonemap="aces"` keeps the label colours best; `none` burns out the whites, `agx` looks washed out.
- `world(horizon=, top=, sun=, fog=, fog_color=, fog_height=)` is quick on the GPU and gives depth haze. `fog(density)` with light beams also runs on the GPU but washes everything out above about 0.03, and its first frame took 6 s extra. `fur()` also runs on the GPU, checked against the CPU picture: a fur-covered Noki at 1080x1920 takes about 28 s at 40 spp (7 s of it building strands). `bob spec` says CPU; that is only true of `bob`, not `bob-gpu`. `snow()` and `rain()` should run there too (Bob's GPU guide lists them) but were not tested here.
- Glowing things: `mat("neon", emissive=(1,0.8,0.4), emission=5)`.
- Conditions work inline: `a if T > 2 else b`. There are no slices or dicts. `keys(T, [(0,v0),(1,v1,"out")])` takes numbers, tuples and colours.
- Lights: `power` is in watts and falls with distance squared: a scene 10 times larger needs 100 times the power. Suns (`light("sun")`, `world(sun=)`) don't.
- ffmpeg's `drawtext` crashes with the brand fonts here; `finish.py` renders the caption with Chrome instead.
- `bob eval -q scene.pipe` checks a script in a fraction of a second. `WT=NO` (not watertight) on the bottle parts is expected and harmless.
