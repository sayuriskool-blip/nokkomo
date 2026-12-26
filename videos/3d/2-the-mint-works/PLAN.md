# Video 2: The Mint Works (Strawberry)

Caption, on screen throughout: **what i think is happening inside the bottle:**
Preview: `previews\2-the-mint-works-preview.mp4` (540x960, 24 fps, 10.0 s). One unbroken take, no cut: the camera really flies through the bottle's opening. First and last frame match (SSIM 0.988).

## Shot list (machine rhythm: 120 bpm, a hit every half second)
| Time | Picture | Camera |
|---|---|---|
| 0.0 to 0.5 s | The closed Strawberry bottle on a table, a tiny rattle | Still, then moving in |
| **0.50 s** | The lid flips open (stops at 0.70 s) | Rises over the rim |
| 0.9 to 1.5 s | Over the opening and in | Tips over and dives |
| 1.5 to 2.9 s | **Wow:** the hall opens up, floor below floor of meshing brass, cream, teal and red gears, pistons, lamps, and the glowing fizz boiler far below | Falls down the open shaft |
| 2.9 to 4.5 s | The press table: a white ball is carried under the press, **stamped at 4.00 s**, and the perfect white oval is left | Hero close-up |
| 4.5 to 6.25 s | The mint pops up (4.5 s) and slides down the spiral glass rail (from 4.75 s) | Chases it |
| 6.5 to 7.4 s | Splash into the fizz boiler, bubbles all round | Follows under the surface |
| 7.5 to 8.4 s | Launch: through the ring-lit tube, up the shaft, out of the opening (8.36 s) | Shoots up with it |
| 8.4 to 9.5 s | It hangs in the air (8.88 s), drops back in (9.30 s), and **the lid snaps shut at 9.50 s** | Swings back to the start |
| 9.5 to 10.0 s | Hold on the frame-0 picture | Same position as frame 0 |

## Sound (`make-audio.mjs`, all from the Nokkomo kit or synthesised)
Lid flip, dive whoosh, deep chord at the reveal; gear ticks on every eighth note; pistons left and right in turn; press hits at 2, 3 and 4 s (the hero's is loudest); a chime for the finished mint; rail ticks that follow it left and right; splash, fizz and plips; launch whoosh; cork pop; lid snap. A small music box and soft bass on the same 120 bpm as temp music.

## What the final adds
- **Materials:** brushed and slightly worn brass with engraved plates and rivets, glossy enamel with reflections, real refracting glass for the rail and pipes, wood grain on the table.
- **Simulation-like detail:** steam puffs with soft volume, sugar dust at the press, thousands of rising bubbles that merge and pop, chains and belts that flex.
- **Light:** visible lamp beams through the haze, sharper depth between floors, depth of field on the mint, motion blur.
- **Size and quality:** 1080x1920, 256 samples, full-resolution bottle and label, rounder gears near the camera.

## Measured render time (one real 1080x1920 frame, 256 samples, full bottle set)
| Moment | Seconds |
|---|---|
| 0.0 s bottle on the table | 4.1 |
| 2.2 s the full hall | 105 on a quieter card, 325 on a busy one |
| 5.2 s glass rail | 126 |
| 7.0 s fizz boiler | 157 on a quieter card, 260 on a busy one |
| 5.2 s with motion blur | 196 |

Other renders shared the card every time, so these are upper figures. **Whole film, 240 frames: about 6 to 11 hours, or about 9 to 16 hours with motion blur**, by far the slowest of the three (haze and glass). At 60 fps, 2.5 times as long, which is not sensible without savings. Rendering 128 samples instead of 256 should roughly halve it (not tested yet).

## Weak points to know
- At about 6.2 s, for a few frames, the mint passes behind the caption as it leaves the rail.
- The blank before the press is a white ball, not yet a mint. It is on purpose (it becomes the oval), but it is the only non-oval white thing in the film.
- The boiler is still a very red shot.
