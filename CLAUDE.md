# Nokkomo

Nokkomo makes **Mouth Watering Mints**: fizzy, sugar-free mints for dry mouth.

## The mints — get this right in every visual
- Oval tablets: a flat side edge and a rounded (domed) oval face.
- Completely white on every flavor. No specks, flecks, color tints or embossed letters.
- Flavor colors go on labels, chips or packaging, never on the mint itself.

## Noki, the penguin mascot (use the Noki kit)
- The mascot is **Noki**. Grandma and Grandpa are also Nokkomo characters. Use them only for Nokkomo work.
- Source of truth: `brand/noki-kit/`. Its `NOKI RULES.docx` and `START HERE - how to use these files.docx` are summarized in this file; read them (e.g. unzip `word/document.xml`) only if something here is unclear.
- Use the kit's images directly; don't redraw Noki by hand or in code. Every kit image has been cut out to a transparent PNG:
  - `flat-sheet-noki.png`, `flat-sheet-grandma.png`, `flat-sheet-grandpa.png`, `family-lineup.png`: full sheets.
  - `poses/`: one file per pose, e.g. `noki-front.png`, `noki-wave.png`, `noki-laugh.png`, `noki-surprised.png`, `noki-blowing-bubble.png`, `noki-side.png`, `noki-back.png`, `noki-three-quarter.png`, plus `noki-detail-*` close-ups. Grandma and Grandpa have the same set (`grandma-skeptical`, `grandpa-asleep`, and so on).
  - `_originals (with backgrounds)/`: the files exactly as the kit was sent.
- Every pose change has to fit the beat. Don't use `noki-blowing-bubble.png` (eyes closed, reads as asleep) unless the scene is actually about sleeping or dozing off; never drop it in as a filler or transition pose. When nothing new is happening, keep the current pose.
- Extra expressions (the user OK'd making them here in Claude): `poses/noki-tired.png` (droopy eyes), `noki-dry-mouth.png` (droopy eyes, beak open, cracked dry tongue out, sweat drop), `noki-parched.png` (> < eyes, tongue out, sweating), `grandpa-dry-mouth.png` and `grandma-dry-mouth.png`. They are face-only edits of the kit's own poses (`noki-front`, `grandpa-surprised`, `grandma-surprised`), drawn by `videos/noki-shorts/_shared/tools/make-expressions.py` in the kit's thick-outline flat style; body, hair and outline stay untouched. Add new faces the same way: always edit an original kit pose, never an edit of an edit.
- For any dry-mouth beat, use these faces (not `surprised`) and push the camera in on the face so the tongue reads at phone size. Always add desert imagery too (sepia + rising sand, dust puffs from the beak, a tiny cactus, a tumbleweed, cracked earth): a tongue alone doesn't read as dry mouth (Sayuri, 2026-10-29). See `videos/noki-shorts/_shared/BRIEF.md`.
- Character rules (posts get rejected without them):
  - **EXACTLY two short, thick hair strands** from one point on every head: black for Noki, gray for Grandma and Grandpa. Nothing may cover them, so no hats.
  - Flat 2D, thick black outline, flat colors, big black eyes with a white sparkle, pink blush.
  - Glasses sit low on the beak: Grandma's are gold, Grandpa's brown.
  - Flippers are rounded paddles. Never draw fingers.
- The older penguin in `videos/ai-experiments/old-penguin-8s-ad/` (a traced SVG rig from the earlier Halloween and Kling ads) is the previous character design. Don't use it for new work.

## Bottles
- Use the kit's bottle PNGs (`bottle-strawberry.png`, `-lemon`, `-watermelon`, `-passionfruit`, now transparent). Paste them in; **never let AI or code redraw a bottle**, because it garbles the label.
- Check that the label reads NOKKOMO.

## What makes a Noki post work (from the kit)
- 7–10 seconds, 3–4 beats. Open on a moment everyone has lived. The action starts at second 0.
- The caption is centered near the top and on screen from the first second.
- The mint is the fix inside the moment, never an ad. One absurd "wow" image in the middle, then a short hold on the payoff.
- The test: would someone send it to a friend saying "this is so us"?
- Keep anything important away from the edges and out of the bottom fifth of the screen (Instagram's buttons cover it).
- Brand-safe: no smoking, alcohol, vaping or anything mean. Most of the audience is students.
- Anything with rules (clocks, phone screens, numbers) is drawn in code or by hand, never by AI.
- Send ideas to Daniel in the format `Caption: ... Beats: 1) ... 2) ... 3) ... Who it gets sent to: ...`. Don't post Noki on personal accounts: Nokkomo posts it with credit. Drop finished work in the kit's `Sayuri_s work (drop your ideas and videos here)/` folder.

## Video workflow (idea → video → Instagram)
Sayuri's internship AI project: a reusable workflow that runs from this folder in any fresh session. Start from `workflow/README.md`.
- **Video subtypes** live in `videos/noki-shorts/_shared/subtypes/` (index: its `README.md`). When Sayuri asks for a subtype by name (e.g. "ASMR video" → `asmr.md`), set the idea's `"style"` and follow that recipe. Add new subtypes and update existing ones there as she gives feedback. Logo end tag stays on unless she says otherwise.
- Two modes, each a project skill: **`noki-auto`** (one prompt → ideas → videos → brand check → post; anything failing the check is held) and **`noki-approve`** (ideas → she picks → video → review/revise → posts only after she says "post it"). Shared steps: `noki-ideas`, `noki-make`, `noki-check`, `noki-publish` (all in `.claude/skills/`).
- Decisions (2026-10-24, from Sayuri):
  - Publish to **smokingpenguin23**, the Nokkomo marketing Instagram account Sayuri owns; **@nokkomomints is ALWAYS tagged as collaborator**. No caption by default. (The kit's "don't post Noki on your own accounts" means personal accounts; posting to smokingpenguin23 is Sayuri's decision and is allowed.)
  - **Update 2026-10-25: posting is manual** (`config.json` → `posting: "manual"`). Sayuri couldn't get through Meta developer registration, so she posts from her phone. After every batch, send ALL its videos in one `SendUserFile` call so she can download them from the conversation. Finished videos are copied to `Noki videos/Not posted yet/`; when she says one is posted, `workflow/scripts/mark_posted.sh <run> [link]` moves it to `Noki videos/Posted/`.
  - **GitHub:** this folder is the private repo `sayuriskool-blip/nokkomo` (one repo for everything; videos are git-ignored). After every batch: commit + push, and attach that batch's videos to a release `batch-<MM-DD>` (see `noki-publish` step 7).
  - **Update 2026-10-29:** Sayuri wants Claude to act on Instagram directly: instagram.com and Meta Business Suite in Chrome (logged in as smokingpenguin23) are allowed for posting, scheduling, inviting @nokkomomints as collaborator and managing the account. The older "never through the Instagram website" line was a misunderstanding. The official API (`workflow/scripts/ig_publish.py`) stays an option if a developer account ever works.
  - Engine: hybrid. HyperFrames + Noki kit images by default; optional Kling AI clips only in approval mode, always under the real bottle/captions/end tag.
  - Runs on demand only (no schedule).
- Every video has a run folder `workflow/runs/<date>-<title>/run.json` (idea, status, render, check, revisions, delivery, post result); `workflow/ideas/history.md` lists everything made. Settings live in `workflow/config.json`.
- Earlier internship instructions asked for 3 videos a week, due Thursday 7 p.m. Confirm the current requirement with Sayuri before building anything deadline-based.

## Brand facts
- The logo reads **NOKKOMO — MOUTH WATERING MINTS** (not "Watering Mouth Mints").
- Brand look: sky-blue backgrounds with polka-dot bubbles (the kit's light blue is #92C6E2), chunky white rounded type with a navy shadow; flavor colors on the bottles.
- Flavors: Strawberry, Lemon, Watermelon, Passion Fruit. Sugar-free, made with xylitol.
- Tagline used so far: "Dry mouth? Not today." / "fizzy · sugar-free · 4 flavors".
- Brand assets (logo, product photos, brand brief) are in `brand/brand-kit/`. Use the real logo (`nokkomo logo.png`), not placeholder type.

## Rules from the brand kit
- Tag @nokkomomints and point people to nokkomomints.com (link in bio).
- It's a refreshing mint. Never call it a treatment, cure or medicine, and never say it treats or prevents anything (legal line).
- No THC: Nokkomo is federally legal and contains none.
- Say the name out loud in videos that have voiceover.

## Folders
Reorganized 2026-10-25 (the folder is the private GitHub repo `sayuriskool-blip/nokkomo`; keep this layout):
```
brand/        noki-kit/ (Noki kit + "Sayuri_s work" delivery folder) · brand-kit/ (logo, photos, brief)
videos/       noki-shorts/ (the series) · one-offs/ (trick-or-treat, cotton-mouth, nokkomo-ad) · ai-experiments/
workflow/     the automation (scripts, config, runs, ideas history, setup guides) + .claude/skills/noki-*
docs/         other Nokkomo documents (genius-project/)
Noki videos/  PC only, git-ignored: Posted/ and Not posted yet/
uploaded vids/ PC only, git-ignored: raw phone footage
```
- `brand/noki-kit/` — the Noki kit (see above).
- `videos/one-offs/trick-or-treat/` — HyperFrames ad "Noki goes trick-or-treating" (12s, 1080×1920). Built from the kit's pose images and bottles. Renders are in `renders/` (latest: `noki-trick-or-treat-12s-v2.mp4`), storyboard frames in `storyboard*/`. `tools/make-audio.mjs` generates its music bed and custom sound effects.
- `workflow/` — the video workflow (config, scripts, runs, ideas history, setup guides); `.claude/skills/noki-*` — its skills.
- `videos/noki-shorts/` — the 9-second Noki shorts series (one HyperFrames project per idea, numbered: `1-8am-lecture` … `8-flavor-face-off` and on). `_shared/` holds the common kit: `lib/noki.js` (the `NK` helper library: place/pose characters, bottle, mint, fizz, rays, end tag) and `noki.css`, upscaled poses in `chars/`, music beds and effects in `audio/` (made by `tools/make-audio.mjs`), `tools/new-video.sh` to scaffold a new short, and `BRIEF.md`, the build brief every short follows (beat sheet, rules, check/render commands).
- `videos/one-offs/cotton-mouth/` — "cotton mouth, taken literally" Noki short (9s).
- `videos/ai-experiments/` — AI-generated videos and projects (Kling clips, HyperFrames ads).
- `videos/ai-experiments/old-penguin-8s-ad/` — earlier vertical HyperFrames ad with the old traced penguin rig (12s; older 8s versions in `renders/` and `_archive/`).

## Rendering HyperFrames ads on this PC
- The HyperFrames CLI is installed globally under Pinokio's miniconda Node. Put `C:\pinokio\bin\miniconda` on PATH (it isn't by default).
- Pinokio's own ffmpeg builds (miniconda and miniforge) crash on this PC. Use the winget ffmpeg (Gyan.FFmpeg) in `C:\Users\PC\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_*\ffmpeg-*\bin`.
- Render at `--fps 60`. Headless Chrome is cached in `C:\Users\PC\.cache\hyperframes\chrome\`; set `HYPERFRAMES_BROWSER_PATH` to it if the CLI can't find it.
