# Video 5, `ramen-show`: Clay, Lemon
Caption (on from frame 0): `me narrating my 1am ramen like a cooking show:`
10 s, 9:16, stop motion: 12 poses a second (120 poses), every pose lasts two frames. Everything is clay. Last pose = first pose.

## Shots
| Time (s) | What happens | Camera |
|---|---|---|
| 0.0 to 0.9 | Noki opens the show, arms wide, and presents a dry noodle brick like treasure | medium, slightly from above |
| 0.9 to 1.7 | Noodles stretch, slap and fold: a curtain of 8 to 10 separate strands draped over both flippers | low, close, from the left |
| 1.7 to 2.4 | A clay knife chops scallions by itself, four chops, Noki conducts | from the right, over the block |
| 2.4 to 3.25 | A whisper, a wind-up, one flipper chop: a brown egg opens into two perfect halves | low, slow push |
| 3.25 to 4.3 | Still talking, but the sentence falters at 3.6, lids get heavy, lips smack, the cracked tongue is out from 4.1; meanwhile the counter breaks into plates, tiles drop off, a clay desert sprouts | wide, starts to push in at 3.7 and runs without a cut into the close-up |
| 4.3 to 5.3 | **Dry face**: heavy lids, cracked tongue, cough of dust; cactus, tumbleweed, wind | the same push-in, close |
| 5.3 to 6.3 | The Lemon bottle rises on a plate of earth, lid clicks, one white mint hops into the beak. Near silence | low, bottle close to the lens |
| 6.3 to 8.4 | **Wow: one rolling clay wave** folds the desert away and lays the kitchen behind it, tile by tile; Noki rides the crest, the bowl fills itself, the lamp drops in | wide, travels and rises, comes home |
| 8.4 to 10.0 | Proud chef, chef's kiss, one slurp, and the next dry brick falls into the bowl: loop | settles into the first frame |

## Sound (all synthesised, `make-audio.mjs`; seconds)
Brick 0.58 | stretch 0.9, 1.15, 1.4 and slaps 1.00, 1.25, 1.50 | chops 1.75, 1.92, 2.08, 2.25 | egg 2.83 | sentence falters 3.58, lips smack 3.67, 3.75, 3.92, 4.0, 4.08, crackle and falling tiles 3.5 to 4.3 | dry rasp 4.05, croak 4.44, cough 4.92 | wind 4.0 to 6.1 | bottle 5.42, lid click 5.67, mint 5.75, lands 6.08 | near silence 6.1 to 6.3 | fizz 6.33, squelching wave 6.4 to 8.6 panned left to right, 112 tiles clack in behind it | ingredients on a rising scale 7.67 to 8.1, ting 8.17 | kiss 9.0, slurp 9.32, brick 9.75. Cooking-show band under it: runs down like a tape when the counter dries, returns with the finished bowl.

## What the final adds
- 1080x1920, full Noki and bottle meshes, wave and counter with twice the grid (`Q = 2` in `gen_set.py`), full-size textures, more bounces.
- Thumbprints that sit still for two poses and then change on the counter and bowl too; crumbs and clay scraps left behind the wave; finer steam.
- The noodle strands with twice the segments and a little sauce shine; more small dents in the wave.
- Real voice pass or a better synthetic voice, music by a composer or from the repo; both are placeholders here.

## Render time, measured
Pose 86 (Noki on the wave, the heaviest shot; 1.3 million triangles) at 1080x1920, 256 samples, 8 bounces, full meshes: **48 s tracing, 79 s from command to file** (GPU at 100 %, shared with the other teams, a wait in the queue included).
Samples needed: against a 1024-sample picture at 540x960, 64 samples give 45.0 dB, 128 give 47.4 dB, 256 give 50.0 dB. The 256-sample frame is clean when enlarged; 128 should be enough and halves the tracing (calculated, not rendered at full size).
- 120 poses at 256 samples: about **2.6 hours** at the measured speed; at 128 samples about 1.8 hours.
- If the camera should glide at 24 frames a second over the 12-pose clay: 240 frames, twice that.
The test frame was made before the thumbprint relief on the wave was added; that adds one texture, not samples.
