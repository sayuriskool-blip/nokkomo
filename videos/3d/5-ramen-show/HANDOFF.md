# Handoff, video 5 (state 09:12)
`tl.py` = time line in poses (12 a second): present 0, noodle 11, chop 20, egg 29, crack 39, dry 52, mint 64, wave 76, hero 102, end 120. `gen_tex.py`, `gen_set.py` make textures and set meshes (all in `mesh\`, `tex\`, finished), `anim.py` writes `data.pipe` and `marks.json`; `props.pipe`, `data.pipe`, `scene.pipe` go after `noki.pipe` (`work/s.sh "0,5,12" out.jpg` = quick CPU stills of poses). `voices.mjs` = voice, not mixed yet. Latest strips: `work/c.jpg` (59,66,70,75), `d.jpg` (79,82,85,87), `e.jpg` (89,92,95,99), `g.jpg` (103,107,109,113). Render only one frame per pose (120 frames) and double it: half the time.
Open error at the stop: `work/s.sh 42,46,49,56` failed with `line 6549 col 12: rot: inst() makes the parts...` (rot must be inside inst). No moving render yet, no sound mix yet.

## The lead's notes on the strips
- Very strong already: the clay kitchen, the striped wave with foam running over wall and counter, the proud chef with the bowl.
- **Caption clash**: the caption covers y 160 to 320 of 960. In the chop, egg, dry and mint shots Noki's eyes and forehead are exactly there. Lower or widen those shots so that the hair starts at about y 325 and the face stays clear, in every shot.
- 59 (dry close-up): two big orange balls sit on the beak and between the eyes; it reads as a mistake. Dust puffs beside the beak, or none. The dry face (heavy lids, cracked tongue) must be the picture.
- 34 (egg): a black hook hangs over the face (the flipper chopping?). Bring the flipper in from the side, face free.
- 95 to 99: thin white steam curls look like fish hooks and cross the face; at 99 white rings around the eyes look like glasses. Thicker soft clay curls beside the face, no rings (or make the fogged-up joke unmistakable).
- Desert light is a little burnt out: the belly must stay white, the mint must read as a pure white oval.
- NOKKOMO on the Lemon bottle readable for half a second (turn and size the bottle in the mint shot).
