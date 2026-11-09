---
name: noki-check
description: Brand-rule gate for a rendered Noki short before it can be posted. Runs the automatic checker plus a visual review of real frames. Used by noki-auto (a failure means HOLD, never post) and noki-approve.
---

# Check a Noki short

`source workflow/scripts/env.sh`, then:

1. **Automatic checks:** `"$WF_PY" workflow/scripts/brand_check.py <project dir> --video <render.mp4> --json <run>/check.json` (add `--no-end-tag` when the run's idea has `"end_tag": false`). It verifies size/fps/length/audio, a caption from frame 0 that sits inside the profile-grid crop (`caption_grid_crop`: top ≥ 300), a last frame that matches the first so the Reel loops (`loop_mismatch`: SSIM ≥ 0.98, error below 0.95), real bottle + logo + handle, no banned words (health claims, substances), no filler sleeping pose, no old penguin rig, and that `hyperframes check` has 0 errors.
2. **Visual review (always, even if step 1 passes):** pull frames from the actual MP4 (`ffmpeg -i <mp4> -vf "select='eq(n\,30)+eq(n\,120)+eq(n\,200)+eq(n\,260)+eq(n\,300)+eq(n\,340)+eq(n\,420)+eq(n\,510)',scale=360:-1,tile=4x2" -frames:v 1 -fps_mode vfr <run>/strip.png`) plus one full-resolution payoff frame (`ffmpeg -ss 7.6 -i <mp4> -frames:v 1 <run>/payoff.png`), the profile-grid view of the cover (`ffmpeg -i <mp4> -frames:v 1 -vf "crop=1080:1440:0:240,scale=360:-1" <run>/grid.png`) and the loop seam (`ffmpeg -i <mp4> -sseof -0.1 -i <mp4> -filter_complex "[0:v]trim=end_frame=1,setpts=PTS-STARTPTS[a];[1:v]reverse,trim=end_frame=1,setpts=PTS-STARTPTS[b];[b][a]hstack,scale=720:-1" -frames:v 1 <run>/loop.png`: last frame left, first frame right), and Read them all. Fail it if caption 1 is cut off or crowded at the edge of `grid.png`, or the two halves of `loop.png` differ. Fail it if: the caption is ever covered or unreadable, a face is covered by a prop, Noki doesn't look like the kit (hair strands, outline), the bottle label isn't NOKKOMO, the dry mouth doesn't read (dry-mouth face + push-in + desert imagery such as sand, dust puffs, a cactus, a tumbleweed or cracks; a tongue alone fails), or anything important sits in the bottom fifth.
3. Record exactly this shape: `run.py set RUN check '{"pass": <auto pass AND visual pass>, "errors": [<the checker's error objects, plus {"code": "visual", "message": "..."} for visual failures>], "warnings": [<the checker's warning objects>], "visual": "<one-line note>", "facts": <the checker's facts>}'` (the checker's report is in `<run>/check.json`). Then status `checked` (pass) or `held` (fail, with the reason).

A held video is never posted automatically. Report it to Sayuri with the reasons and the strip image.
