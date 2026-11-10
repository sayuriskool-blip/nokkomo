# Method 2: shared frame + custom sequence (recommended default)

**Idea:** reuse only the shared frame ([README](README.md)): caption, camera pull-back, dry-mouth beat with desert imagery, bottle and mint, fizz wow, payoff and end tag, loop back, sound-sync plumbing and checks. Every satisfying sequence is still designed from scratch, so nothing visible repeats beyond what's already shared on purpose.

**Cost:** estimate (not measured): it could cut about a third to a half of each video's tokens, because builders stop rewriting the frame and spend their effort only on what makes the video unique.

**Risk:** low. The frame is already the same in every video; it's the brand's recurring format, and viewers should recognize it.

## What a builder would still write for each video
- **The scene:** the room or setting, props and characters, drawn in the kit's flat thick-outline style.
- **The satisfying sequence:** what the objects are, how they move, how it speeds up, the "unfinished" state at frame 0 and the big completion hit.
- **Its sounds:** custom ASMR sounds built from `_shared/tools/asmr.mjs`, synced to the picture through `timing.js`.
- **The reset:** how the sequence returns to frame 0 for the loop.

## Settings the shared frame would take
- Caption 1, the payoff caption, and the wow caption (default `mouth: watered 💧`).
- Flavor (which bottle PNG) and where the bottle appears.
- Characters, and which one has the dry-mouth beat.
- Camera: the hook zoom and focus point, the push-in target on the dry-mouth face.
- Timing: when the sequence pauses for the dry-mouth beat (about 3.3 s under the 11-09 "longer opening" rule) and when it finishes after the fizz.
- End tag on or off.

## Why it doesn't make videos look the same
What makes a video feel fresh is the objects, the motion, the sound and the camera, not the bookkeeping underneath. Example: `21-packing-for-break` and `25-grandpas-puzzle` both "fill the gaps in a grid", yet one has suitcase pieces dropping in with a soft thud and the other has puzzle pieces sliding in with a wooden click, so they don't feel alike. With this method every sequence is still made fresh.
