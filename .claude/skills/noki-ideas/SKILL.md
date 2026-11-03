---
name: noki-ideas
description: Generate new Noki (Nokkomo Mints penguin) short-video ideas in the Noki kit's pitch format, checked against what has already been made. Used by noki-auto and noki-approve; also use it on its own when Sayuri asks for video ideas.
---

# Noki ideas

1. Read `CLAUDE.md` (brand + Noki kit rules), `workflow/config.json` (`ideas_per_round`, length), `docs/decisions.md` (Sayuri's decisions and why, newest first) and `workflow/ideas/history.md` (everything already made or pitched). If a subtype is asked for, also read its recipe in `videos/noki-shorts/_shared/subtypes/`, change log included. Never repeat a moment from the history, and lean on what worked: the "Sayuri's verdict" and "Instagram results" columns show which moments, characters and styles she liked and which performed.
2. Write `ideas_per_round` ideas (or the number asked for). Each idea is one everyday moment students have lived, where dry mouth is the problem and the mint is the fix inside the moment (never an ad). Rules for every idea:
   - 7–10 s, 3–4 beats: hook at second 0 → the problem escalates into one absurd "wow" image → mint → short hold on the payoff.
   - Caption in the kit's style, e.g. `me 45 minutes into an 8am lecture:` (shown from the first frame).
   - Characters only from the kit: Noki, Grandma, Grandpa (their real poses, plus the extra dry-mouth faces). Two hair strands on every head, so no hats.
   - Brand-safe: no smoking, vaping, alcohol, drugs or anything mean; most viewers are students. No health claims (never "treats/cures/prevents"). No other brands.
   - Rotate flavors (Strawberry, Lemon, Watermelon, Passion Fruit) and mix characters across a round.
   - The "send it to a friend" test: who would someone send it to, saying "this is so us"?
3. Present them as a numbered list in the kit's format (this is also how ideas get sent to Daniel):
   `Caption: … Beats: 1) … 2) … 3) … Who it gets sent to: … · Flavor · Characters`
   and keep a machine-readable version for each, to save as the run's idea:
   ```json
   {"title": "The gym", "slug": "the-gym", "caption": "me 2 minutes into the stairmaster:",
    "beats": ["…", "…", "…", "…"], "who": "your gym buddy", "flavor": "watermelon",
    "characters": ["noki"], "wow_caption": "mouth: watered 💧", "payoff_caption": "leg day? done.", "music_mood": "gym"}
   ```
   `caption` shows from frame 0, `wow_caption` at the 5.1 s payoff (default `mouth: watered 💧`, or `mouths:` for a group), `payoff_caption` with the end tag. `flavor` is one flavor or a list (e.g. all four for a group idea). `characters` uses `noki`, `grandma`, `grandpa`.
   Optional `"style"`: subtypes are listed in `videos/noki-shorts/_shared/subtypes/README.md`; when Sayuri asks for one by name, set `"style"` to its key and follow its recipe's idea rules. "ASMR video" → `"style": "asmr"` (an "oddly satisfying" short: a sound + visual element from frame 0 that builds; `music_mood` is then `"asmr"`; recipe `subtypes/asmr.md`).
   Optional `"end_tag": false` (no logo / @handle / website at the end) only when Sayuri asks for it; the end tag stays on by default.
   `music_mood` must be one of the beds in `videos/noki-shorts/_shared/audio/` (lecture, grandma, party, wake, coffee, present, gym); pick the closest.
4. Logging ideas: `noki-make` adds each idea to `workflow/ideas/history.md` once its video is rendered (status "made"); `noki-publish` changes it to "posted" and records Sayuri's verdict; the Instagram results are filled in later (`workflow/README.md` → "Recording what worked"). Ideas that are only pitched go under "Ideas pitched but not made yet".
