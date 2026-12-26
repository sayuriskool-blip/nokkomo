# State, video 6: stage 1 finished, round 2 notes done
Preview, sheet and PLAN.md are done (previews folder). Loop SSIM 0.969, 240 frames, audio mean -17.4 dB, max -2.4 dB. Round 1 is kept in `backup/` (scene, sound, MP4, frames).
- `src/join.sh` joins and checks the scene -> `full.pipe`; `src/strip.sh NAME "[t,t]" COLSxROWS [width]` -> `work/NAME.jpg`
- `nohup bash src/pieces.sh 0-48 48-96 > work/r.log 2>&1 &` renders frames (24 fps, end not included) -> `work/frames/f_####.png`
- `./make.sh` : frames + sound + caption -> `work/new.mp4` to look at; `./make.sh publish` also replaces the preview and the sheet. Sound alone: `node src/audio.mjs`
- `src/rooms.py` = back walls of the rooms, `src/pics.py` = living panels, `src/final1.sh T` = one frame at final quality with timings
- `work/shots`, `work/s1..s4`, `work/m1..m4` are leftovers and can be deleted
Known weak: caption over moving panel borders 6.5 to 7.9 s, slight line crawl on panel edges, dust cloud lies in front of the belly, side neighbours in the duck close-up are only slivers, nobody has listened to the sound.
