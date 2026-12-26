# Video 1: The Drought (Lemon)

Caption, on screen throughout: **my mouth after explaining my major to every relative:**
Preview: `previews\1-the-drought-preview.mp4` (540x960, 24 fps, 10.0 s). One continuous camera move with one hidden cut. First and last frame match (SSIM 0.977).

## Shot list
| Time | Picture | Camera |
|---|---|---|
| 0.0 to 1.4 s | Cracked desert at golden hour, table mountains, cactus. A tumbleweed hops past (0.12, 0.58, 0.99 s). A giant white mint hangs over the dunes like a moon | Low glide over the plates |
| 1.4 to 2.8 s | The mint climbs, tips over and drops | Tilts with it |
| **2.80 s** | Impact: dust ring, plates jump, chips rain down | Shakes, then steadies |
| 2.9 to 4.6 s | Fizz bubbles race along the cracks; water fills them plate by plate | Starts to rise |
| **4.65 s** | The Lemon bottle bursts up out of the mint | Rising |
| 4.7 to 7.4 s | **Wow:** a foaming ring of water and blossom races to the horizon; grass, flowers and lemon trees spring up behind it; waterfalls break out of the table mountains at about 7.1 to 7.4 s | Big crane-up over the whole ring |
| 7.4 to 9.0 s | The bottle as the monument in the oasis, label to camera | Comes down and settles |
| 9.0 to 9.5 s | A golden gust of straw, petals and mints fills the frame; hidden cut inside it at 9.5 s | |
| 9.5 to 10.0 s | The gust clears on the frame-0 desert | Same position as frame 0 |

## Sound (`make-audio.mjs`, all from the Nokkomo kit or synthesised)
Dry wind; tumbleweed crunches; falling whoosh; deep impact and raining chips; crack ticks running outward; fizz; water with rising plips, one per filled plate; bottle burst and chime; bloom pops climbing a pentatonic scale as each tree arrives; waterfalls, two birds; hero chord at 8.15 s; gust. Quiet synth pad as temp music.

## What the final adds
- **Materials:** fine sand grain and crumbling plate edges, real leaf and petal shapes, translucent lemons, wet darkened soil at the waterline, sparkling water with foam.
- **Simulation-like detail:** more dust with soft volume, plates that chip and settle, splashes at the ring's front, grass and branches that sway after they pop, drifting petals.
- **Light:** sun shafts in the dust, sun glints on the water, soft depth of field on the bottle, motion blur.
- **Size and quality:** 1080x1920, 256 samples, full-resolution bottle and label, denser trees near the camera.

## Measured render time (one real 1080x1920 frame, 256 samples, full bottle set)
| Moment | Seconds |
|---|---|
| 1.0 s desert | 14.0 |
| 4.2 s fizz and water | 27.8 |
| 7.2 s full oasis (2.1 million triangles) | 24.1 |
| 4.2 s with motion blur | 75.0 |

Measured while two other renders shared the card, so alone it should be faster. **Whole film, 240 frames: about 1.5 hours, or about 4 hours with motion blur.** At 60 fps, 2.5 times as long: about 4 or 10 hours. Extra detail in the final would add to this.

## Weak points to know
- The oasis trees are simple rounded shapes; from the high shot they look toy-like (it suits the miniature look, but is a choice).
- The caption stays on for the whole film and covers part of the horizon during the wow shot.
