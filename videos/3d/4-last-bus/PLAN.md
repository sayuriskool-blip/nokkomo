# Video 4, last-bus: Movie Fur, Watermelon
Caption (whole film): `me yelling "WAIT" at the last bus of the night:`  |  10.000 s, 240 frames at 24 fps, loops (frame 239 = frame 0)

| Shot | Film time | What happens |
|---|---|---|
| 1 | 0.00 to 1.10 | From inside the bus, through the rear window: Noki waddles flat out after us, waving, and falls behind |
| 2 | 1.10 to 2.05 | Low beside Noki, 67 to 55 degrees round from behind: face in profile, both hair strands up with a light edge, leaning far forward, flippers flapping with the steps, whole body in the left and centre of the picture, the bus pulling away on the right; the skid begins |
| 3a | 2.05 to 4.20 | Skid, breath, shout: only a puff of dust. The dry patch creeps out from the feet, cracked earth, dunes, cactus, tumbleweed. Push-in on the dry face (3.4 to 4.2) |
| 3b | 4.20 to 6.02 | Idea, the real Watermelon bottle (NOKKOMO readable 4.6 to 5.3), one mint, bubbles, huge breath, cheeks full, near silence |
| 3c | 6.02 to 6.46 | WAIT, from the front: a bright ring bursts out of the beak and races past the lens (core frames 145 to 148, echoes to 150), fur and hair blown back, camera shake, sand blown away |
| 4 | 6.46 to 8.87 | **Wow moment:** the ring rolls down the whole street in a wave of blasted powder, windows and lamps light house by house, wet reflections. The camera gains on the ring, so it grows and its legs leave the frame. It breaks on the bus (7.96): brake lights, rocking, hiss, doors open, warm light on the wet street |
| 5 | 8.87 to 10.0 | Through the rear window again: two happy hops, a white gust of streaking flakes (window full for two frames, 9.58 and 9.63), Noki is running again = frame 0 |

The shout is seen twice (story time 6.25 to 6.46, front and then behind). `T` and `_F` at the top of `scene.pipe` and `Tof`/`Fof` in `make-sound.mjs` hold that map.

## Sound (all synthesised, `make-sound.mjs`)
0.00 engine inside the bus, a crunch for each planted foot (0.12, 0.28, 0.45 ... 1.62), music 120 bpm | 1.10 engine outside, fading | 1.72 skid | 2.28 gasp | 2.65 failed shout + dry puff, music sags and stops | 2.8 to 3.6 sizzle, earth cracking | 2.9 to 5.8 desert wind, three low twangs 3.42 to 3.92 | 3.35 cough | 3.64 cactus | 4.24 idea | 4.42 bottle, 4.60 rattle, 4.80 lid | 5.11 mint, 5.13 beak shuts | 5.15 fizz | 5.45 inhale | 5.87 to 6.02 near silence (-42 dB) | 6.02 WAIT + boom, street echoes, rumble that sinks with distance | 6.5 to 8.0 one tick per house, one bell note per pair of houses, rising | 7.96 bus hit, brakes | 8.42 hiss, doors, two-note bell | 8.93 and 9.30 hops, happy voice | 9.42 gust, engine again.

## What the final adds
1080x1920, full fur (furd 1) and full meshes (lo_ 0); motion blur on run, skid, ring and gust; finer snow and dune meshes; finer, softer powder; a proper melting edge with wet rim; frost on the rear window; more samples in the belly fur and the wet road; a mixed and listened-to soundtrack.

## Render time
One real frame of the reworked ring shot (film time 6.6 s, work/final-test2.png, ungraded), 1080x1920, 40 spp, furd 1, lo_ 0: tracing 10.5 s, acceleration structure 3.6 s, **19.9 s in all** with start, loading and building. No other render held a queue slot when it ended.
240 frames x 20 s = **about 1.3 hours** on one queue slot, without motion blur. The fur close-ups were not measured at this size; at the kit's studio figure of 38 s a frame for every frame it would be 2.5 hours. Motion blur runs the script 8 times a frame (the kit measured about 4 times slower), so use it only on the fast shots.

## Make it
`build.sh` -> `render.sh s1|s2|s3a|s3b|s4a|s4b|s5 SPP FURD` (or `patch.sh FIRST N SPP`) -> `make.sh`.
