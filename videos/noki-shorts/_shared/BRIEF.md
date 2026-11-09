# Brief for building one Noki short (shared by every video agent)

You are building ONE vertical video (1080×1920, 60 fps, 9 s unless told otherwise, with sound) for Nokkomo's mascot Noki, in HyperFrames.
Work ONLY inside your own video folder under `videos\noki-shorts\<your-folder>\`. Read `_shared/` but never edit it, and never touch other video folders.
Ignore the `CLAUDE.md` / `AGENTS.md` that `hyperframes init` puts in your folder if they mention `/hyperframes` skills or `npm run`: this brief replaces them.

## Read first
- `C:\Users\PC\OneDrive\Nokkomo\CLAUDE.md` (brand + Noki kit rules; follow them exactly. The kit's `.docx` rules are summarized there).
- `videos\noki-shorts\_shared\lib\noki.js` (helper library `NK`) and `noki.css` (shared styles). Your project has copies in `assets/lib/`.
- `videos\noki-shorts\1-8am-lecture\index.html`: a finished reference video (one character). `videos\noki-shorts\8-flavor-face-off\index.html`: three characters, multiple bottles, a camera pan. Copy their structure (head, scene/stage layers, captions, end tag, audio tags, timeline style).

## Your project already contains (in `assets/`)
- `chars/` (kit pose images, 2x upscaled, transparent; sizes in `chars/poses.json`; side/walking poses: `noki-side`, `grandpa-side`, `grandma-side`). Place them ONLY with `NK.place(...)`, switch with `NK.pose(tl, who, name, t)`. Never redraw a character.
  - **Noki:** `front` (neutral), `wave` (one flipper raised; also "holding the bottle up"), `laugh` (eyes shut happy, beak open; the payoff), `surprised` (one eye winking, flippers on cheeks: "oh no"), `side`, `three-quarter`, plus the dry-mouth set: `tired` (droopy eyes), `dry-mouth` (droopy eyes, beak open, cracked dry tongue, sweat drop), `parched` (> < eyes, tongue out, sweating; the peak).
  - **Grandma** (gold glasses, pearls, lilac cardigan): `neutral`, `front`, `laugh`, `surprised` (beak open "O"), `skeptical` (droopy unimpressed eyes), `dry-mouth`.
  - **Grandpa** (brown glasses, gray brows, brown vest): `neutral`, `front`, `laugh`, `surprised` (beak open "O", flippers on cheeks), `asleep` (ONLY when he is actually asleep), `dry-mouth`, `side`. Grandma also has `side`.
  - The dry-mouth faces are edits of kit poses (`noki-front`, `grandma-surprised`, `grandpa-surprised`); new faces are made with `_shared/tools/make-expressions.py`, never drawn in the composition.
- `brand/`: `bottle-strawberry|lemon|watermelon|passionfruit.png` (use `NK.bottle`, never redraw; pass the flavor as a literal string so the brand check can verify it), `nokkomo-logo.png`.
- `sfx/`: chime, click-soft, fizz, impact-bass-1, pop, sparkle, whoosh, whoosh-short, wind (mp3).
- `audio/`: music beds `music-<lecture|grandma|party|wake|coffee|present|gym>.wav` and effects `blah, alarm, snore, creak, clap, crunch, heartbeat, jitter, huff` (wav). Use `ffprobe` for lengths; keep each `<audio>` data-duration ≤ its file length.
- `lib/`: gsap.min.js, noki.js, noki.css. `fonts/`.

## The 9 s beat sheet (the music beds are timed to it)
- 0.0: HOOK. The action is already happening at frame 0, with something attention-grabbing (a smash zoom, shake, flash or object slamming in). Caption 1 (`idea.caption`) is on screen and fully drawn from frame 0: frame 0 is the cover, and the profile-grid thumbnail is cut from it (see "Profile grid and seamless loop").
- ~0.9–4.6: the relatable problem escalates into something absurd. The dry-mouth beat uses the dry-mouth faces (tired → dry-mouth → parched) with a camera push-in on the face so the tongue reads at phone size. **Desert imagery is required:** a tongue alone doesn't read as dry mouth. For about 1–1.5 s during the push-in, add at least two of: the scene tinting sepia with sand rising, dust puffs from the beak, a tiny cactus sprouting beside the tongue, a tumbleweed rolling past, cracked-earth lines, heat shimmer or a blazing sun. Keep them behind or beside the face (never covering it or the caption), and clear them when the mint lands. Reference code (search for these, don't trust line numbers): `1-8am-lecture/index.html`, the timeline block under the comment `// 2.6 – 4.4  the mouth dries out: the room turns into a desert` (`#sand`, `#cracks`, `#weed`, and the sepia filter on `#board`); `7-the-gym/index.html`, the block under `// ---- the Sahara: dust from the beak, cactus, tumbleweed` (`#dust` puffs, `#cactus`, `#weed`).
- ASMR style: the opening satisfying sequence runs longer, about 0–3.3 s, and the dry-mouth beat fits into about 3.3–4.45 s (`subtypes/asmr.md`, "Longer opening").
- 4.6–5.05: the bottle(s) appear (pasted kit PNG) and a plain white oval mint flips into each beak that needs it (`NK.mintArc`, `NK.mint`). The mint is the fix inside the moment, never an ad.
- 5.1: WOW, the one absurd payoff image: `NK.flash`, `NK.raysOn`, `NK.burst` fizz bubbles, "FIZZ!" if it fits, laugh poses. Caption 2 = `idea.wow_caption`, default `mouth: <span class="tl">watered</span> 💧` (`mouths:` for a group).
- 7.3–8.5: short hold on the payoff with caption 3 (`idea.payoff_caption`) and the end tag (`NK.endTag`: logo + `@nokkomomints · nokkomomints.com`).
- 8.5–9.0: LOOP BACK. Return to the exact frame-0 picture, so the last frame equals the first and the Reel loops seamlessly (next section).
- Several flavors (`idea.flavor` as a list or "all four") are fine: one `NK.bottle` per flavor.

## Profile grid and seamless loop (Nokkomo's notes, 11-09)
- **The headline stays fully visible in the profile view.** The profile grid shows each Reel's cover (frame 0) as a centered 3:4 crop: only y 240–1680 of the 1080×1920 frame. Caption 1 must sit entirely inside it, so the shared `.cap` sits at top 320. Never move caption 1 above y 300 (an inline `top` included; `brand_check.py` errors with `caption_grid_crop`), keep it to 3 lines at most, and keep its first line short enough that it doesn't run into the top-right corner, where the grid draws the Reel icon. Up to 11-05 every caption sat at top 236–240, right on the cut, and the first line was clipped in the grid.
- **The last frame equals the first** so the Reel loops without a visible jump. From about 8.5 s, fade out the end tag and caption 3, and bring everything back to its frame-0 state: scene, camera (`#stage` zoom/pan), poses, props, particles and caption 1. Use a quick move that fits the video: a whoosh-wipe, the camera swinging back, or the element resetting (the jar empties, the leaves blow back). Land exactly on that state by the last frame (8.983 s at 60 fps) and hold it for a few frames.
  - Build it with `NK.loopBack(tl, 8.5, 0.42)`, called after every other tween. It reads each animated element's frame-0 value from the timeline itself and tweens back to it (pose images swap at the midpoint), so the ending can't drift from the opening. Then add the caption tweens, after it so it doesn't capture them: `gsap.set("#cap1b", { opacity: 0 })`, fade `#cap3` out at 8.5 (0.15 s) and `#cap1b` in at 8.65 (0.2 s). `#cap1b` is a clip copy of caption 1 (`data-start="8.6" data-duration="0.4" data-track-index="3"`, same text and markup); if the project styles `#cap1` (font size, width), give `#cap1b` the same rule or the copy wraps differently and the loop SSIM drops (0.914 in Thanksgiving speech until fixed). Add a whoosh at 8.5 (`assets/sfx/whoosh-short.mp3`, ~0.45 s, volume ~0.35, a free audio track).
  - Lessons from 15–17 (11-05 batch, fixed 11-09): end every wiggle, hop, breathing loop and clock spin by 8.5, because tweens still running after it override the loop-back. Fade the end tag out fast by hand (`skip: ["#logo", "#handle"]`, then 0.15 s to opacity 0 with `#cap3`), or it sits over the returning hook. Pass `skip` for anything that must reset differently and do it by hand: a speech bubble that resets while hidden and pops back small; a clock hand that spins forward to 1440 instead of rewinding to 0. Seeded particles (`NK.seedRand`) must end where frame 0 has them, or be hidden in both.
  - Sound: the last ~0.1 s leads into the first sound (no click, no hanging note). In ASMR videos the hook's first hit then plays right on the loop.
  - Check it: snapshot at `0` and `8.98` and compare the two frames. `brand_check.py` compares the rendered MP4's first and last frames (SSIM): below 0.95 is an error and below 0.98 a warning (`loop_mismatch`). Every video up to 11-05 ended on the end tag (0.66–0.81).

## ASMR style (when the idea has `"style": "asmr"`)
The full recipe (idea rules, sound kit table, design lessons, checks) is in `_shared/subtypes/asmr.md`; read it too.
The goal is an "oddly satisfying" loop of sound and picture that starts at frame 0 and keeps building, so nobody scrolls away. It should feel less like an ad.
- **Sound is the star.** Write `tools/make-audio.mjs` in your project. It imports `../../_shared/tools/asmr.mjs` (`A.tick` ceramic mint tap, `tink` glass, `crunch` snow step, `fizz` soda crackle, `plip` bubble pop, `rattle`, `pour` into a jar, `lid` twist, `swish` paper, `pad` soft bed, `chime`), computes every event time, mixes them into `assets/audio/asmr.wav` (stereo) and writes the same times to `assets/timing.js` with `A.writeTiming`. `index.html` loads `assets/timing.js` before the timeline code and animates every visible hit at exactly those times. Run it with `node tools/make-audio.mjs` from your project folder and re-run it after every timing change.
- **From frame 0:** the first sound lands within 0.1 s, matched by a visible action. No silent intro, no establishing shot.
- **Progression:** the same element repeats and intensifies. It accelerates, layers, rises in pitch and moves through the stereo field (`pan`), building to the mint at 4.6–5.05 s. Vary every hit slightly (`A.rr` on freq/vol) so it never sounds looped.
- **Visual satisfaction:** precise, rhythmic, perfectly aligned motion: things landing exactly in place, chain reactions, filling to the brim, clean lines, symmetry, smooth easing, a close camera. Every sound has a visible cause on screen in the same frame.
- **Music:** none, or only `A.pad` very quietly (about 0.1 of the ASMR level). No house whooshes, risers or impacts: ASMR sounds only.
- **5.1 s wow:** the fizz is the ASMR climax. `A.fizz` crackle plus `A.plip` bubble pops in a rising-pitch pattern, matched to visible bubbles popping one by one.
- **Ending:** the end tag stays unless the idea has `"end_tag": false`. With `"end_tag": false`, there's no `NK.endTag`, no logo, no @handle and no website. Hold on the finished satisfying image with caption 3 and a quiet fizz tail. The bottle on screen (with its NOKKOMO label) is the only branding. Either way, the last 0.5 s loops back to the frame-0 picture ("Profile grid and seamless loop").
- Captions and every other house rule still apply. Brand check: `brand_check.py <project> --video <mp4> --no-end-tag`.

## Layout and camera
- One character: scale 0.75–0.85, centered, feet at y≈1450. Two or three: keep feet on one line and match the kit's family lineup, where Noki is about 80% of the grandparents' height (e.g. grandparents 0.6–0.65, Noki 0.5–0.55); spread them so no one covers another's face.
- Nothing important below y 1536 (bottom fifth) or on the extreme edges. Nothing may cover the caption band (y≈310–580), including during zooms: fade or move anything that would sit under it.
- During the dry-mouth push-in, props that sit high (talk bubbles, signs, vents, heat waves) slide up into the caption band: fade or drop them before the zoom starts, and keep the top of the character's hair below the caption. If caption 1 wraps to 4 lines, shrink it (about 80 px) until it fits on 3.
- Rays (`NK.raysOn`) and flash layers go BEHIND the cast and furniture, never on top: on top they stripe the faces (11-05 Flight home).
- Camera: zoom/pan the `#stage` layer; put `NK.shake` on a separate wrapper (e.g. `#shaker` around `#stage`), because shake sets x/y and resets them to 0. When zooming in on someone off-center, clamp the focus point or draw the scenery wider than 1080 so no stage edge shows.

## Rules (from the kit and earlier mistakes)
- Use the exact caption wording from the idea. Centered at the top (`.cap`, top 320; caption 1 never above y 300). Use `.cap.dark` on dark scenes.
- Pose changes must fit the beat; otherwise hold the current pose. The eyes-closed `blowing-bubble` pose is never used as filler (only if the scene is about sleeping). Laugh poses are fine at the payoff.
- Draw props and scenery in HTML/SVG/CSS with thick dark outlines and flat colors to match the kit style. Backgrounds and atmosphere effects BEHIND characters; props and text bubbles never cover a face (except a deliberate gag).
- Brand-safe: no alcohol, smoking or vaping, nothing mean. Never say the mint treats, cures or prevents anything. No brand names other than Nokkomo.
- Deterministic only: no Math.random (use `NK.rand` after `NK.seedRand(n)`), no Date, no network.
- Initial hidden states go through `gsap.set` outside the timeline, not `tl.set` at 0.
- Before tweening a CSS `filter` (the desert sepia), `gsap.set` its full starting value, e.g. `filter: "sepia(0) saturate(1) brightness(1)"`. Tweening from `none` starts brightness at 0 and the scene flashes charcoal mid-fade (11-05 Windy walk, Finals flashcards).
- Objects already moving at frame 0 (leaves mid-flight) start at time 0 partway through their path, never at negative times: GSAP shifts the whole timeline to fit them.

## How to build, check, render (Git Bash, from the Nokkomo folder)
```bash
source workflow/scripts/env.sh            # puts hyperframes, node, ffmpeg on PATH on this PC
cd "videos/noki-shorts/<your-folder>"
hyperframes check .                       # the gate: "Check passed" with 0 errors
hyperframes snapshot . --at 0,0.2,0.6,1.5,3.0,4.3,4.9,5.5,6.5,8.3,8.98 --no-end -o frames --describe false
hyperframes render . --fps 60 -o renders/<your-folder>.mp4
```
Warnings that every house video gets and that are fine: `line_unread` on the closing caption/handle (1.7 s hold vs a 2 s guideline), `composition_file_too_large`, `nested_structure_needs_subcomposition`, `timeline_track_too_dense`, rays/bubbles escaping their containers. Fix any other warning that shows a real problem.
The `index.html` in your folder is a blank scaffold: Read it once, then overwrite it fully.
After each snapshot, Read `frames/contact-sheet*.jpg` and actually look: fix covered captions, faces hidden behind props, cluttered or illegible moments, things cut off, and anything in the bottom fifth. The 0 s and 8.98 s frames must look identical, and the 0 s frame must show all of caption 1 below y 300. Iterate until it looks clean. Then render, check the MP4 with `ffprobe` (1080x1920, 60 fps, length as planned, audio stream present), delete the `frames/` folder, and stop.

## Report back (short)
The render path, 3–5 lines on what happens beat by beat, and anything you could not get right or any judgment call you made.
