# ASMR Noki shorts: the recipe

A video subtype. When Sayuri asks for an **"ASMR video"** (or "satisfying", "ASMR batch", …), make it this way. It's the process behind the 10-26 batch (`9-mint-dominoes`, `10-first-snow`, `11-grandmas-mint-jar`), which she approved for its sounds and for how closely every sound matches the object or action on screen.

**End tag:** the logo, @nokkomomints and website end tag stays ON unless she says to leave it off. The 10-26 batch had `"end_tag": false` because she asked for it.

## 1. The idea
- An everyday moment students have lived, built around **one satisfying physical element** with a sound you can almost feel. Examples: mints toppling like dominoes (ticks), fresh-snow footsteps (crunch), mints pouring into a glass jar (pour + rising pitch, lid clicks). Others that fit: page flips, bubble wrap, rain on a window, ice in a glass, zipper, keyboard, peeling a sticker.
- **Completion hook (Sayuri, 11-09):** frame 0 already shows the sequence part-way, with the unfinished part in plain view (empty slots in a suitcase, full bubbles left, piece-shaped holes, a word counter at 1500 / 2000, half a lattice), and a hit lands at 0. Viewers stay to see it finish, so the completion is the biggest, most satisfying hit (the last piece, the last bubble, the final click) and the payoff holds on the finished state (`21`–`26`; Sayuri's favorites were `21-packing-for-break`, `22-bubble-wrap` and `23-pie-lattice`).
- **Longer opening (Sayuri, 11-09):** let the satisfying sequence run longer before the dry-mouth beat: about **0–3.3 s** (the 11-09 batch ran it 0–2.2 s). Keep the pull-back inside that stretch, then make the dry-mouth beat tighter (about 3.3–4.45 s: dry-mouth face + push-in + desert imagery, all still required) and keep the mint at 4.6–5.05, the fizz at 5.1, the payoff at 7.3 and the loop at 8.5–9.0.
- The element starts at **frame 0** and **progresses**: it accelerates, layers (a second character joins in sync), rises in pitch, moves left↔right, or fills toward a perfect end state. It builds to the mint at 4.6–5.05 s.
- The dry-mouth beat (kit dry-mouth faces + push-in) still happens, folded into the same moment: up all night, cold air, waking from a nap. It **must include desert imagery** (BRIEF.md: sepia + rising sand, dust puffs, a tiny cactus, a tumbleweed, cracked earth). The 10-26 and 10-29 batches only showed the tongue, and Sayuri asked for the desert look from the earlier shorts. Give the desert its own ASMR sounds that match what's on screen: a sand hiss as it rises (`A.swish`, low, long), soft dusty puffs, the dry tumbleweed rustle (a light `crunch`, no squeak) with each bounce, and a tiny crack as the ground splits.
- The 5.1 s wow is the **fizz**: crackle plus bubbles that pop one by one on a rising pentatonic scale, sometimes transformed (bubbles → snowflakes).
- The payoff hold is **the finished satisfying image**: a completed spiral of fallen mints, two matched footprint trails, a jar full exactly to the brim.
- **Then it loops:** in the last 0.5 s the scene resets to the exact frame-0 picture (BRIEF.md, "Profile grid and seamless loop"), so the Reel repeats with no jump. The reset can be satisfying in itself (the jar tips empty, the leaves blow back into the air, the dominoes stand back up), with its own sound leading into the hook's first hit.
- Idea JSON: `"style": "asmr"`, `"music_mood": "asmr"`, and `"end_tag": false` only if asked. Rotate flavors and characters as usual.

## 2. Sound: `_shared/tools/asmr.mjs`
Everything is synthesized in code: deterministic, stereo, 48 kHz. Each generator returns a mono clip peak-normalized to 1; `A.mix(track, clip, t, vol, pan)` places it.

| Sound | Use it for | Tips |
|---|---|---|
| `tick({freq, ring, body, bright})` | ceramic mint tap, domino, landing | freq 2.5–4.5 kHz; vary ±4% every hit |
| `tink({freq, len})` | glass | first mints on an empty jar floor |
| `crunch({len, squeak, low, grains})` | snow step, gravel | vary len/grains/squeak every step |
| `fizz(dur, {density, hiss, env})` | the wow, fizz tails | `env` shapes the swell; keep the tail quiet |
| `plip({freq})` | bubble pop | rising pentatonic, one per visible pop |
| `rattle`, `pour(dur,{f0,f1})`, `lid({clicks})`, `swish`, `chime` | shaking the bottle, filling (rising "fill-up" pitch), twisting a lid, paper, the perfect-fit moment | |
| custom (built in a project's make-audio from the primitives) | glow-stick crack: 4 bright `tick`s within ~10 ms + a `crunch` at ~35 ms (grains ≈1500, high-passed 2.6 kHz) + a quiet `tink` 4.3–5.3 kHz; thick-soup blop: `plip` 180–500 Hz, len 0.08–0.15 s + low-passed body; chunk plop: low plip + splash noise | see `13-glow-stick-sleepover`, `14-cauldron-soup`, `12-pumpkin-carving` |
| `pad(dur, notes)` | optional bed | about 0.1 of the ASMR level, or none. No house whooshes, risers or impacts |

**Sync pattern (the reason it works):** each project's `tools/make-audio.mjs` computes every event time, often from the same geometry the picture uses (the chain path, the footprint spacing, the jar rows). It writes `assets/audio/asmr.wav` **and** `assets/timing.js` (`window.T`, via `A.writeTiming`). `index.html` loads `timing.js` before the timeline, and every visible hit is placed at `T[...]`. Picture and sound come from one list, so they can't drift. Re-run `node tools/make-audio.mjs` after any timing change.

Rules that made the sound feel real:
- **Every sound has a visible cause in the same frame**, and nothing visible makes a sound you can't see. A character who is off screen stays silent (in First snow, Grandpa's crunches only start once he's in shot).
- **Pan follows the object's x position** on screen, or alternates left/right per foot.
- **No two hits identical**: randomize freq, length and volume with `A.rr`.
- **Mix:** the ASMR element leads. The fizz/plip climax sits only slightly above it; turn the plips down if they dominate.
- Small extra touches earn their place: a dry crackle on the dry tongue, a shuffle crunch on the turn, a tock when the chain hits the bottle, quiet ticks as a glint runs along the finished pattern.
- **Pan by on-screen x, camera included:** put the camera keyframes in `make-audio.mjs` (exported as `T.cam`, with the same `camAt` in `index.html`), so each sound is panned by where its object is on screen at that moment; the stereo then narrows naturally during a pull-back (`19-finals-flashcards`).
- **Desert sounds get masked:** keep the long sand hiss/swish low (about 0.13–0.2) under the dust puffs (about 0.7), tumbleweed rustles and cracks (about 0.6), or you won't hear them.
- **Paper and leaves from the primitives:** card slap = band-passed noise decay (~15 ms) + a high click + a low thump; page flick = an upward-sweeping band-pass noise burst; dry rustle = `crunch` with no squeak, high-passed at 1.4 kHz (`19-finals-flashcards`, `20-leaf-pile`).

## 3. Picture
- Open close (about 2–2.4×) on the element already in motion, then pull back to reveal the scene and the characters. During the close hook, hide characters who would only show as slivers at the edges.
- Satisfying motion: precise landing positions, chain reactions, neat rows (offset/hex packing), filling to an exact level, symmetric layouts, smooth easing, little squash on contact.
- Mints are plain white ovals. Standing on edge, show a light-grey rim (#cdd3d9) as the flat edge, and lie them flat as they fall.
- **Bottle:** the kit PNG has its cap drawn on, so never pour from it. Pour from a drawn prop (a scoop or bowl) and stand the bottle beside it with the label facing camera. A mint popping from the cap during a shake or tip is fine (house convention).
- **Walking:** use `noki-side`, `grandpa-side`, `grandma-side` (mirror them to walk left→right), and add a small waddle-hop per step.
- Watch the caption band: dark scenes use `.cap.dark` (navy failed contrast on a night wall). Fade or move anything that would slide under the caption during camera moves; keep characters low until the shot is wide enough.
- **Finish or pause the element before the dry-mouth push-in** when its sources are spread across the frame, so nothing out of shot makes a sound (glow sticks, pumpkin pieces). Fill the gap with small on-face sounds (a dry crackle on the tongue).
- **Dark scenes that brighten as the element progresses:** tween `filter: brightness()` on the room and cast layers (never on the element or the mints); this also hides characters during the close hook. Alternatively, characters can stand up from behind a long tablecloth during the pull-back.
- **Liquid surfaces:** a bubble is a circle centred on the bottom edge of an `overflow:hidden` wrapper sitting on the waterline, swelling from `transformOrigin: 50% 100%`, so it reads as a dome. The same trick makes chunks sink cleanly.
- **Pieces that pop out** (carving): put the score lines exactly over a dark hole, and give the flying piece a light "flesh side" so it reads as a solid chunk on a phone.
- When a bottle stands beside a character, layer it above the cast and props so flippers and spoons never cover the label.
- If `NK.mintArc` crosses an eye, write a custom arc that clears the face. Route bubbles so they don't cover faces or the bottle label.
- **Close hook vs. caption band:** a 2×+ hook on something a tall character holds puts that character's head under the caption band. Before picking the hook zoom, work out where the caption band (screen y 310–580 since 11-09; 220–470 before) lands on the stage at that zoom and focus point, and make sure no head top falls inside it (`20-leaf-pile` settled on about 1.8×).
- **Keep characters out of shot until their whole head fits:** during the pull-back, hold them behind the desk/table and pop them up at the first moment the camera shows the whole head (compute it in `make-audio.mjs` and save it to `timing.js`, as `19-finals-flashcards` does). A half head at the frame edge fails review.
- **Long captions vs. the push-in:** a caption that wraps to 4 lines pushes the band down (to y≈600 with the caption at top 320) and covers the hair strands during the dry-mouth close-up. Shrink it to 3 lines (about 82 px) and aim the push-in low enough that the hair stays below the caption.
- **Night scenes turning to desert:** sepia on a dark room reads as muddy grey. Lay a warm desert-sky gradient (burnt orange → sand, about 0.9 opacity) behind the cast, and switch yellow caption highlights to white over it.
- **Two characters working one object** (raking, sweeping): mirrored side poses facing each other read best. The prop pivots at the flipper tip, the body lunges a few px per stroke, and the character turns to a front pose for the dry-mouth beat (`20-leaf-pile`).

## 4. Building a batch (what worked)
1. Shared work first, done by the main session: anything new in `_shared/` (sounds, poses, checker options), so builders never edit shared files.
2. Create the runs and scaffold the projects (`run.py new`, `new-video.sh`), then use **one builder subagent per video, in parallel**, each confined to its own project folder. Use the prompt template below.
3. Review each finished render yourself (section 5) before delivering it.

### Builder prompt template
Fill in `<…>`. These were the prompts used for the 10-26 batch, trimmed to the reusable parts.

```
You are building ONE Noki short for Nokkomo Mints in HyperFrames, in the ASMR style. Work in Git Bash; always
`source workflow/scripts/env.sh` from C:\Users\PC\OneDrive\Nokkomo first.
Project folder (scaffolded): videos\noki-shorts\<N-slug>   Run: workflow\runs\<run-id>
Work ONLY inside your project folder (plus the run's `doc` field and scratch files under <scratch dir>). Other agents
are building sibling videos: never touch other video folders, _shared/, workflow/scripts/ or other runs. Don't commit,
deliver or post.

Read first and follow exactly: CLAUDE.md (mints white ovals, kit PNGs only, two hair strands/no hats, paddles not
fingers, dry-mouth faces + push-in + desert imagery (sand/dust/cactus/tumbleweed/cracks, see BRIEF), nothing in the bottom fifth or under the caption band, brand-safe, no health claims);
videos/noki-shorts/_shared/BRIEF.md (esp. "ASMR style"); videos/noki-shorts/_shared/subtypes/asmr.md (this recipe);
_shared/tools/asmr.mjs (whole file); reference compositions <closest existing ASMR short + one character reference>;
assets/lib/noki.js. End tag: <ON (NK.endTag) | OFF: no endTag, logo, @handle or website>.

The idea (exact caption wording): <idea JSON>
Captions: 1 from frame 0 (fully drawn, top ≥ 300: the profile grid crops y 0–240); wow at 5.1 as `mouth(s): <span class="tl">watered</span> 💧`;
payoff at 7.3. 8.5–9.0: loop back to the exact frame-0 picture (last frame = first frame; BRIEF "Profile grid and seamless
loop"). 9 s, 1080×1920, 60 fps.

Design notes (your judgment can improve these): <scene; the ASMR element and how it progresses with concrete numbers
(event count, interval curve, freq range, pan); camera (tight hook → pull back → dry-mouth push-in); 4.6–5.05 mint;
5.1 fizz wow; finished-image hold; any prop/bottle constraints>.

Steps:
1. tools/make-audio.mjs (imports ../../_shared/tools/asmr.mjs) → assets/audio/asmr.wav (9.0 s stereo) + assets/timing.js.
2. Overwrite index.html; load assets/timing.js first; drive every visible hit from T; one <audio> for asmr.wav 0–9 s;
   deterministic only (NK.seedRand/NK.rand).
3. hyperframes check . (0 errors); snapshot --at 0,0.2,0.6,1.5,3.0,4.3,4.9,5.5,6.5,8.3,8.98 (+ hit times); READ the
   contact sheets and actually look (0 s and 8.98 s identical); fix and iterate.
4. Render --fps 60 to renders/<N-slug>.mp4; ffprobe (1080×1920, 60 fps, 9.0 s, audio, report channels); -share.mp4
   if > 10 MB; pull 3–4 frames from the MP4 at hit moments to confirm picture matches the timing.
5. brand_check.py <project> --video <mp4> [--no-end-tag]; fix every ERROR.
6. Only if config.json → delivery.storyboard_doc is true (off since 11-09): run.py set <run-id> doc '<plot, 12 rows, music, sfx, poses>'. Always: run.py set <run-id> video "<render path>".  7. Delete frames/.
Report: render path, beat by beat, brand check result, how you verified sync, judgment calls, anything not right.
```

## 5. Checks (all of them, every video)
- **Sound kit sanity**, after changing `asmr.mjs`: render every generator, confirm no NaNs and non-zero RMS, and look at an ffmpeg spectrogram (`showspectrumpic`) to see that each sound sits in its band (tick resonance, the pour's rising sweep, fizz crackle 2–10 kHz).
- **Builder self-checks:** HyperFrames check with 0 errors; contact sheets read and fixed; the WAV is measured at the scheduled hit times (energy about 3× background on-beat vs about 1.1× when shifted 30 ms; onsets within 1 ms in the MP4); the MP4 audio matches the WAV at 0 offset; frames pulled from the MP4 at hit moments (e.g. the last mint still falling one frame and seated the next, exactly on its chime).
- **Main-session review:** `brand_check.py … [--no-end-tag] --json <run>/check.json`, plus a 12-frame strip from the actual MP4 and a full-size payoff frame (crop in on the bottle). Fail it if the caption is ever unreadable, a face is covered, the dry mouth doesn't read, the mints aren't plain white ovals, the label doesn't read NOKKOMO, anything important sits in the bottom fifth, caption 1 is cut off in the profile-grid crop, or the last frame doesn't match the first (`noki-check` step 2).
- **Measuring tips:** keep a short, quiet hit at least 0.06 s clear of loud neighbours (or turn it up), or the energy test reads it as weak even when it's on time. WAVs pulled from an MP4 with ffmpeg carry a LIST chunk (`-map_metadata -1 -fflags +bitexact`, or parse the chunks); the workflow venv has no numpy, so measure with a small Node script.
- **Not verifiable by Claude:** how it actually sounds. Levels are measured, not heard, so tell Sayuri to listen with headphones.

Then the normal publish steps (`noki-publish`): storyboard doc (only when turned on), OneDrive + Not posted yet, Google Drive (every finished video; posted ones then leave OneDrive), posting on instagram.com, all videos in one SendUserFile call, GitHub commit and release, and last, the batch's lessons added to this file (the right section + a Change log line + "Last updated" in `README.md`).

## Change log
- 2026-11-09: Sayuri's review: Packing for break, Bubble wrap and Pie lattice are her favorites (satisfying; the viewer keeps watching to see the completion). Future ASMR videos make the opening sequence longer (about 0–3.3 s) with a tighter dry-mouth beat. Posting of this batch happens in another conversation.
- 2026-11-09: completion-hook batch (Packing for break, Bubble wrap, Pie lattice, Essay at 3am, Grandpa's puzzle, Grandma's scarf), end tag ON, all with the `NK.loopBack` seamless loop and caption 1 inside the profile grid; six builders in parallel on the laptop. Review catches: keep wall windows/props out of the caption band, keep the bottle clear of the @handle pill at the payoff. Not yet reviewed by Sayuri.
- 2026-10-26: first ASMR batch (Mint dominoes, First snow, Grandma's mint jar): `asmr.mjs` sound kit, timing.js sync pattern, `--no-end-tag` checker option, side poses for Grandma and Grandpa.
- 2026-10-29: Sayuri approved the batch ("the sounds are good", and the sound effects are well matched to the objects and actions), so it's saved as a subtype. The logo end tag stays ON unless she asks otherwise.
- 2026-10-29: Halloween ASMR batch (Pumpkin carving, Glow stick sleepover, Cauldron soup), end tag ON. Added lessons on pausing the element before push-ins, brightening dark scenes, liquid-surface bubbles, popping pieces, bottle layering, custom sounds and measuring tips. Themed ASMR works: set `"theme"` in the idea (e.g. `"halloween"`) and give builders the palette plus a cute, never-scary note.
- 2026-11-05: November ASMR pair (Finals flashcards, Leaf pile), end tag ON, built in a Linux cloud session. Added camera-aware panning, desert-sound levels, paper/leaf sounds, hook-zoom vs. caption band, hiding characters until fully in shot, long captions vs. push-ins, night-to-desert skies and two-character tool work. Not yet reviewed by Sayuri.
- 2026-11-09: Nokkomo's notes on the posted reels: caption 1 must be fully visible in the profile grid (`.cap` moved to top 320; the grid crops y 0–240) and the last frame must equal the first so the Reel loops (the reset is part of the satisfaction). `brand_check.py` checks both.
- 2026-10-29: Sayuri: the dry mouth must read clearly. Desert imagery (as in 8am lecture / the gym) is now required on every dry-mouth beat, with matching ASMR sounds; the two ASMR batches showed only the tongue.
