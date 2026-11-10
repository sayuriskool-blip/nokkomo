# Templates (ideas, not built yet)

Ideas for making Noki shorts faster and with fewer tokens by reusing work instead of writing every video from scratch. Recorded 2026-11-09, while planning a run of about 100 videos. Nothing here is built or used by the workflow yet; Sayuri will turn it into something usable later.

**Why:** in the 11-09 batch (`videos/noki-shorts/21-*` to `26-*`), each builder used about 270,000 tokens and 17–33 minutes per video, and rendering was only about 1 minute of that. Most of the cost was Claude rewriting the same parts of every video. At that rate, 100 videos would take about 27 million tokens.

**The worry:** a template must not make every video look the same. The satisfying sequence (what moves, how, what it sounds like) is what viewers notice, so it has to stay varied. Only the parts that are already identical in every video, on purpose, get shared.

## The shared frame (both methods use it)
These parts are the same in every video today. They're the brand's recurring format, and builders currently rewrite them each time:

| Part | What it does now | Where it comes from today |
|---|---|---|
| Caption 1 | centered, top 320, fully visible in the profile grid | `videos/noki-shorts/_shared/lib/noki.css` (`.cap`) |
| Hook → pull-back camera | close (about 2×) on the sequence, then pull back to show the scene and characters, who appear only once their whole head fits | written per video (`#stage` zoom/pan) |
| Dry-mouth beat | dry-mouth faces + push-in + desert imagery (sepia, sand, dust puffs, cactus, tumbleweed, cracks) with matching sounds | written per video; rules in `_shared/BRIEF.md` and `_shared/subtypes/asmr.md` |
| Mint moment | bottle (kit PNG) pops up, white mint flips into the beak at 4.6–5.05 s | `NK.bottle`, `NK.mint`, `NK.mintArc` |
| Fizz wow at 5.1 s | flash, rays, bubble burst, `mouth: watered 💧`, fizz crackle + rising plips | `NK.flash`, `NK.raysOn`, `NK.burst`; `A.fizz`, `A.plip` |
| Payoff + end tag | caption 3 at 7.3 s, logo + @handle | `NK.endTag` |
| Loop back at 8.5–9.0 s | everything returns to frame 0; caption 1 comes back | `NK.loopBack` + a `#cap1b` clip |
| Sound sync | one list of hit times drives both picture and sound | `tools/make-audio.mjs` → `assets/timing.js` (`A.writeTiming`) |
| Checks | `hyperframes check`, snapshots, render, `brand_check.py` | the same commands every time |

The timing follows the beat sheet in `_shared/BRIEF.md`, including the 11-09 rule that ASMR openings run longer (the satisfying sequence about 0–3.3 s).

## The two methods
1. [**Shared frame + pattern library**](1-shared-frame-and-pattern-library.md): the cheapest. The sequence comes from a small library of reusable motion types, each with settings. Needs a rotation rule so it doesn't get repetitive.
2. [**Shared frame + custom sequence**](2-shared-frame-and-custom-sequence.md): the recommended default. Only the frame is shared; every sequence is still designed from scratch.

For comparison, today's way (everything custom) is the most varied and the most expensive.

**A middle path for a big run:** use method 2 by default, and method 1 only for variations of a sequence that did really well (for example a second bubble-wrap-style video with a different object).
