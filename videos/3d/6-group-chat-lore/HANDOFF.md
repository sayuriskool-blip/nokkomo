# Handoff, video 6 (state 09:14)
`src/assets.py` (page layout, panel meshes, broken bubble and frame pieces, lettering) wrote `src/layout.pipe`, `layout.json`, `mesh\`; `src/backdrops.py` + `printed.py` wrote `tex\bg-*.png`; `src/loops.pipe` with `src/toon6.sh` + `src/ink6.py` rendered **384 finished living-panel frames** in `work/loops/ink_0000..0383.png` (Noki moments, 24 frames each; the duck and the bitten cookie are the lore); `src/pics.py` composites them over backdrops, one numbered picture per panel and frame (check whether it has run). `src/noki6.pipe`, `kit6.pipe` = local rig and helpers. `src/scene.pipe` = the whole film, just written; `src/stills.sh` renders its stills; `full.pipe` = joined.
Open error at the stop: `line 292 col 98: expected an operation after '|', found '('` in the joined file. **No still of the real scene has ever been seen.** No sound yet.

## The lead's notes
- The loop moments (gasp, sneaking, magnifying glass, cookie, duck) are charming and clearly Noki.
- Get the scene through `bob eval`, then one strip of 12 moments over the whole 10 s before anything else. Judge: is Noki large in panels 1 to 3; does the crumbling bubble read; does the pull-back look like one composed page.
- If the full scene turns out too heavy or too complicated, simplify the flight, never the acting or the pull-back.
- Caption covers y 160 to 320 of 960: keep faces and sound words out of there.
