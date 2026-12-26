# Working rules for the three Noki video agents (stage 1: previews only)

## Do the work yourself
You are the animator of one video. Do everything yourself. Start no further agents, no workflows, no delegated tasks, no new threads.

## Read first, in this order
1. `C:\Users\PC\Nokkomo-3D\BRIEF.md`  2. `C:\Users\PC\Nokkomo-3D\BRIEF-NOKI.md`  3. `C:\Users\PC\Nokkomo-3D\shared\README.md`  4. `C:\Users\PC\Nokkomo-3D\shared-noki\README.md`  5. `shared-noki\src\test-clip.pipe` (comic: also `test-clip-toon.pipe`)
Then look at your approved still in `noki-3d-looks\` and at `previews\noki-pose-sheet.png`.

## Safety on this PC (from the owner, no exceptions)
- Nobody is near this PC and it is controlled only by Chrome Remote Desktop. Never do anything that could cut it off: no reboot, shutdown, sleep or sign-out; no driver, BIOS, WSL or Hyper-V changes; no Wi-Fi, VPN, Tailscale or firewall changes. Do not stop Ollama, Tailscale, T3 Code or Chrome Remote Desktop.
- Write only in your own folder `C:\Users\PC\Nokkomo-3D\N-<slug>\` and your own files `previews\N-<slug>-*`. `shared\`, `shared-noki\`, `noki-3d-looks\`, `tools\` and all other video folders are read only: copy what you need. The repo `C:\Users\PC\OneDrive\Nokkomo` is read only: no edits, commits, pulls or pushes.
- Do not post, upload, commit, push, message anyone, spend credits, download AI models or music, or install or update anything (Bob, Blender and the rest stay as they are). No owner name or email in any request. You need no internet.
- Kill only processes you started yourself, by their own process id. Never kill by name (`taskkill /IM`, `pkill bob`): other teams are rendering.
- Every GPU render goes through `bash /c/Users/PC/Nokkomo-3D/tools/gpu-render.sh`. Never call `bob-gpu render` directly. CPU renders: `nice -n 15`, one at a time.
- If the GPU runs out of memory, say so in your report. Do not unload other people's models.

## How to work
1. **Block out with stills.** Low samples, thin fur, `st_=1` mode: 8 key moments in one queue slot. Look at them with Read, enlarged. Fix staging, camera, light and faces here, where it is cheap. Do not start the moving preview until the stills tell the joke with the sound off.
2. **Then the moving preview**, 540x960, 24 fps, about 10 s. Ask for many frames per call (two to four pieces), in the background with a log, and wait for the result. A foreground command stops after 10 minutes.
3. **Check your own work as a strict viewer**: extract frames every 0.25 s into sheets and look; look at 4 to 6 consecutive frames enlarged at every fast move; compare Noki with the approved still; check the first and last frame (SSIM > 0.95); `ffprobe`; `volumedetect`; line up sounds with the action in the frame numbers.
4. Fix, render again only the pieces that changed, and finish with the three deliverables.

## What will be judged, in this order
1. **Is Noki alive and appealing?** Weight (squash before, stretch during, settle after), anticipation before every move, eyes and head lead and the body follows, overlapping hair and flippers, blinks, arcs, holds that let a pose be read. Never a sliding or floating statue; planted feet do not slide. Faces readable at phone size: Noki large in the picture for the acting beats.
2. **Is the joke clear with no explanation**, on a phone, on the first watch? One idea per shot. Dry mouth = the dry face in close-up with a push-in, plus at least two desert signs (sand, dust puffs, cactus, tumbleweed, cracked earth).
3. **Is the camera cinematic?** Lens, height and movement chosen for the feeling; foreground depth; light that shapes. Not one flat front view.
4. **Is the wow moment really there**, big, at about 6 to 8 s, and does it look designed?
5. **Do sounds land on the action** within a frame or two, and does the mix breathe (a near silence before the big moment)? Temp music bed synthesised or from the repo's own audio.
6. Same Noki as the still: proportions, exactly two hair strands with nothing over them, big black eyes with white sparkles, blush, orange beak, three-toed feet, paddle flippers with no fingers.
7. Brand: real bottle label, never mirrored, NOKKOMO readable for at least half a second; mints oval and pure white; one mint; no medical claim anywhere; nothing mean, no alcohol, smoking or vaping.
8. Layout at 1080x1920: caption centred, top at y 320 (never above 300), at most 3 lines, on from frame 0; faces and action between y 660 and 1530; nothing important below 1536 or near the edges. The top of the picture may hold scenery.
9. The last frame flows into the first (loop).

## Deliverables
- `previews\N-<slug>-preview.mp4`: 540x960, 24 fps, about 10 s, H.264 yuv420p, AAC audio that is not silent.
- `previews\N-<slug>-sheet.png`: 6 to 8 key frames with time stamps.
- `N-<slug>\PLAN.md`, one page: shot list with timings, the wow moment, sound list with times, what the final adds, and the render-time estimate for the final from **one real 1080x1920 test frame of your heaviest shot at final quality** (say samples, seconds, and whether the GPU was shared).
No final-quality render beyond that one test frame (two if your shots differ a lot).

## Your final message
Paths of the three files; what happens, in two sentences; measured seconds per 1080x1920 frame and the total estimate; what you checked and how; what is weak, missing or not checked. Be blunt: a weakness you name can be fixed, one I find by myself costs a round.
