# Nokkomo 3D: three cinematic videos (stage 1 = rough 3D previews)

Client: Nokkomo **Mouth Watering Mints** (fizzy, sugar-free mints). The owner calls it "Nakomo Mints".

## What the owner asked for
- Three videos that are far more 3D than the existing ones: cinematic, detailed, expensive-looking, visually satisfying, complicated and sophisticated, at the level of a big-studio (Warner Brothers-class) animated film. That is a quality bar only: use no Warner Bros. characters, logos or music.
- Made with **Bob** (the 3D engine for AI agents, already installed).
- **Previews first.** To save time and tokens, show the plan before the real render: the 3D world blocked out, the objects in place, a camera pass through it, and rough sound effects. The owner approves, and only then is the real version made.

**Stage 1 (now) ends at the previews. Do not start final-quality renders.**

## Stage 1 deliverables, in `C:\Users\PC\Nokkomo-3D\`
For each video N (1, 2, 3):
- `previews\N-<slug>-preview.mp4`: 540x960 vertical, 24 fps, about 10 s, H.264 yuv420p + AAC, with the full camera move, the main action blocked and animated, the caption, rough SFX synced to the action and a temp music bed. Low samples are fine. It must read clearly as the video it will become: real colour blocking and lighting mood, not untextured grey.
- `previews\N-<slug>-sheet.png`: contact sheet of 6 to 8 key frames with timestamps.
- `N-<slug>\PLAN.md`: one page. Shot list with timings, the wow moment, sound list, and what the final adds over the preview (materials, simulation-like detail, lighting, sample count), with a render-time estimate measured from a real test frame at 1080x1920.

## The three concepts
All three: 9:16, one unbroken camera move if possible, last frame = first frame so the Reel loops. New worlds, not repeats of past videos (dominoes, jar pouring, puzzle, bubble wrap and so on are used up). What the owner likes most: satisfying things you keep watching to see completed, with each sound matched exactly to its object.

1. **`1-the-drought`, Lemon.** Caption: `my mouth after explaining my major to every relative:`
   An epic miniature desert at golden hour: cracked earth plates, dunes, a tiny cactus, a rolling tumbleweed, dust in the light. A giant white mint rises over the horizon like a moon, descends, and lands with a shockwave. Fizz bubbles race along the cracks, water fills them plate by plate, and the desert blooms outward in rings into a lemon-grove oasis. The camera cranes up to the real Lemon bottle standing as the monument at its centre. Wow moment: the ring of water and blossom racing to the horizon.
2. **`2-the-mint-works`, Strawberry.** Caption: `what i think is happening inside the bottle:`
   Start on the closed bottle on a table. The cap flips, and the camera dives in to an impossibly large clockwork factory of brass, glass and strawberry-red enamel: meshing gears, pistons, a press stamping perfect white oval mints, spiral glass rails, a fizz boiler with bubbles in glass pipes. One hero mint is followed through every station, all in rhythm, then shoots up and out. The cap snaps shut: same frame as the start. Wow moment: the reveal of the full factory's depth.
3. **`3-last-final`, Passion Fruit.** Caption: `the second i submit my last final:`
   A dorm desk at night, buried in finals mess. A click of submit, and gravity lets go: books, flashcards, pencils, mug, lamp and laptop lift off, the ceiling opens into a purple-gold passion-fruit nebula, and everything orbits a white mint as its moon, with fizz bubbles as planets. Then it all reverses into place and the desk assembles itself, click by click, perfectly tidy, bottle in the middle. The loop closes by a hidden cut back to the mess. Wow moment: the full orbital system in one wide shot.

Improve these if you see something better, but keep the three worlds clearly different from each other.

## Brand rules (from the Nokkomo repo; posts get rejected without them)
Repo: `C:\Users\PC\OneDrive\Nokkomo` (**read only**: no edits, commits, pulls or pushes). Its local copy is 2 commits behind, only in `studio/`, which does not matter here. Read `CLAUDE.md` first, then `videos\noki-shorts\_shared\BRIEF.md` and `videos\noki-shorts\_shared\subtypes\asmr.md` for timing, captions and sound.
- **Mints:** oval tablet, flat side edge, domed oval face, completely white in every flavour. No specks, tint or embossed letters.
- **Bottle:** the label must be the real artwork, never redrawn or generated. Model only the bottle's *shape* in 3D and map the untouched artwork on it (`brand\brand-kit\Product photo 1.jpg` shows the true form and proportions; `brand\noki-kit\bottle-*.png` has all four flavours). It must read NOKKOMO, unmirrored and undistorted. The real cap is a white flip-top dome with a small side tab.
- **Noki the penguin:** in videos 1 to 3, use the kit PNGs (`brand\noki-kit\poses\`) as a flat cut-out wherever Noki appears; do not sculpt Noki there. The owner has approved a 3D Noki, but only for a separate fourth video, made in another thread after picking a look.
- **Claims:** a refreshing mint. Never a treatment, cure or medicine; never "treats", "prevents" or "fixes" dry mouth. No THC, smoking, alcohol, vaping or anything mean.
- **Layout (at 1080x1920):** caption on screen from frame 0, centred, top at y 320 and never above 300; chunky white rounded type with a navy shadow (fonts in `videos\noki-shorts\_shared\fonts\`). Nothing important in the bottom fifth or near the edges.
- **Logo:** `brand\brand-kit\nokkomo logo.png`, unaltered.

## Bob: facts already checked on this PC
- Bob 1.3 (newest release, 2026-12-24): `C:\Users\PC\.local\bin\bob.exe` and `bob-gpu.exe`, checksums verified, security-reviewed, MIT. In Git Bash run `export PATH="$HOME/.local/bin:$PATH"` first. Do not reinstall or update it.
- Learn it with `bob spec`, then `bob spec materials|scene|anim|rig|sculta|cli` as needed. Skill: `C:\Users\PC\.claude\skills\bob\` (`scenes.md` too). Source and 40+ examples: `C:\Users\PC\AppData\Local\Temp\claude\9d8c63eb2f6a7fe9\043ae4ce-3c86-4f73-ad12-26368439390f\scratchpad\bobsrc\bob\examples\`.
- Bob is its own modeller and path tracer. It does not drive Blender; it exports GLB that Blender can open. Blender is not installed and stage 1 does not need it. Do not install it.
- `render(frames=, fps=)` reruns the script per frame with `t` and `frame`. `--render x.y4m` or `bob-gpu render --gpu --out x.y4m` writes video; ffmpeg turns it into MP4.
- An OBJ loaded with its own UVs keeps them for `texture=`. That is the way to put the real label on a bottle: generate the bottle mesh with UVs in Python, then `load()` it.
- Speed measured here: a 2-part scene, 540x960, 48 samples, 12 frames in 3.0 s on the GPU.

## Rules for this computer (nobody is near it; it is only reachable remotely)
- No reboot, sign-out, sleep, driver, BIOS, WSL, Hyper-V, Wi-Fi, VPN, Tailscale or firewall changes. Do not stop Ollama, Tailscale, T3 Code or Chrome Remote Desktop.
- The owner agreed to unload the local AI model, so about 22 GB of the RTX 4090 is free (Ollama itself keeps running). Always render through `C:\Users\PC\Nokkomo-3D\tools\gpu-render.sh` (same arguments as `bob-gpu render`): it lets 3 GPU renders run at once and queues the rest. If the model gets loaded again and memory runs short, say so in the report; do not unload it yourself.
- CPU renders: run with `nice -n 15`, one at a time per agent, so the remote desktop stays responsive.
- Work only inside `C:\Users\PC\Nokkomo-3D\`. Each video agent writes only in its own `N-<slug>\` folder and to its own files in `previews\`.
- Do not post, upload, commit, push, message anyone, spend credits (Kling, HeyGen and similar) or download AI models. Do not put the owner's name or email in any request.
- Sound: use the repo's own audio (`videos\noki-shorts\_shared\audio`, `sfx`, and the generators in `_shared\tools\*.mjs`) or synthesise it. No downloaded music.
