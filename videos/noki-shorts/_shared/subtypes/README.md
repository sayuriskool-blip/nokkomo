# Video subtypes

Each file here is the saved recipe for one kind of Noki video. When Sayuri asks for a video by its subtype name ("make an ASMR video"), set the idea's `"style"` to the subtype's key and follow its file on top of `../BRIEF.md`. Videos without a `"style"` are the standard house short.

| Subtype | Key (`"style"`) | Ask for it with | Recipe | Approved examples | Last updated |
|---|---|---|---|---|---|
| ASMR | `asmr` | "ASMR video", "satisfying video" | [asmr.md](asmr.md) | `9-mint-dominoes`, `10-first-snow`, `11-grandmas-mint-jar` (10-26); Halloween: `12-pumpkin-carving`, `13-glow-stick-sleepover`, `14-cauldron-soup` (10-29) | 2026-11-09 |

## Adding or updating a subtype
- **New subtype:** add `<key>.md` here using the sections below, add a row to the table, and test it on a batch before calling it approved.
- **Update:** edit the subtype's file when Sayuri gives feedback or a batch teaches something (`noki-publish` does this as its last step after every batch). Change its "Last updated" date and add a line to its change log. Point to selectors or comment text in reference projects, never line numbers.
- Shared code a subtype needs (sounds, helpers, poses) goes in `_shared/` (e.g. `tools/asmr.mjs`). The recipe file explains how to use it.
- Every subtype still follows `CLAUDE.md` and `../BRIEF.md` unless its file says otherwise. The logo end tag stays ON unless Sayuri asks to leave it off.

## Sections every recipe file has
1. **When to use it:** what she says, and what makes this subtype different.
2. **The idea:** what makes a good one; idea JSON fields (`"style": "<key>"`, …).
3. **Sound / picture / build:** how it's made: tools, patterns, design rules and lessons learned.
4. **Builder prompt template:** the subagent prompt to fill in for each video.
5. **Checks:** everything to verify before delivery.
6. **Change log:** date: what changed and why (Sayuri's feedback, a batch's lessons).
