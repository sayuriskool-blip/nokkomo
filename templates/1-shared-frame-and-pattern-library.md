# Method 1: shared frame + pattern library

**Idea:** reuse the shared frame ([README](README.md)) *and* build the satisfying sequence from a small library of reusable motion types. A new video becomes mostly settings: which pattern, which objects, how they move, what they sound like, where the camera goes.

**Cost:** the cheapest of the two methods. Estimate (not measured): it could cut more than half of each video's tokens, because builders would write very little new code.

**Risk:** sameness. If the same pattern shows up too often, viewers notice the same paths and the same rhythm even with different objects.

## The patterns
Each one is a motion type that several different videos could use. Most already exist in a past video, which shows how different the same pattern can look:

| Pattern | What happens | Already used in |
|---|---|---|
| Fill a grid | pieces drop or slide into exact gaps until none are left | `21-packing-for-break` (items thud and lock), `25-grandpas-puzzle` (pieces slide and snap) |
| Pop along a path | a snake or wave of hits travels through a field of items | `22-bubble-wrap` |
| Weave | strips go over-under one at a time | `23-pie-lattice` |
| Chain reaction | each item knocks over the next, speeding up | `9-mint-dominoes` |
| Stack and build | items slap onto a pile that grows to a perfect shape | `19-finals-flashcards`, `20-leaf-pile` |
| Rise to a fill line | a container fills to an exact level, pitch rising | `11-grandmas-mint-jar` |
| Grow row by row | something lengthens one row at a time toward a target | `26-grandmas-scarf` |
| Counter or progress bar | a number or bar climbs to a goal, drawn in code | `24-essay-at-3am` |
| Peel or pop to reveal | pieces come away to reveal a finished shape | `12-pumpkin-carving` |
| Light up one by one | items switch on in sequence into a finished ring or row | `13-glow-stick-sleepover` |
| Sort by color | mixed items sort into neat color groups | not used yet |

## Settings a pattern would take
- **Objects:** what the items are, their shapes and colors (flavor colors on things, never on the mints).
- **Layout:** the grid, path or container, and the "unfinished" state shown at frame 0 (empty slots, items left, holes).
- **Motion:** drop, slide, flip or press; the speed-up curve; a little squash on contact.
- **Sound:** which `asmr.mjs` sound, its pitch range, a rising pitch as it fills, pan by on-screen position, the big final hit.
- **Completion:** what the last hit is and what the finished state looks like during the payoff.
- **Reset:** how it goes back to frame 0 for the loop, and its sound.
- **Camera:** hook zoom and focus point, pull-back timing.

## Keeping it from getting repetitive
- **Rotation rule:** don't use the same pattern twice in the same week of posts (for example Mon/Tue/Wed plus the extra days).
- Vary the parts viewers notice most: the objects, the type of motion (drop vs. slide vs. press), the sound, the camera angle (top-down vs. front) and where the sequence sits in the frame.
- Keep room for fully custom sequences ([method 2](2-shared-frame-and-custom-sequence.md)) so the library doesn't become the only option.
- Add a variety check to review: compare a new video's pattern and look against the last few posted.
