# Nokkomo

Everything for Nokkomo **Mouth Watering Mints** content: the Noki character and brand kits, every video project, and the automation that makes new videos. Private repo.

**Looking for the finished videos?** They're under **[Releases](../../releases)**, one per batch (e.g. "10-22 batch"), ready to download.

## Computer-only dashboard

Open **[Video Studio](studio/README.md)** for the local webpage that creates, edits, uploads, and schedules videos. On Windows, open `studio/Start Studio.cmd`; on macOS open `studio/Start Studio.command`. Connect your own coding-agent account and the shared publishing services in Computer setup.

## What's where

| Folder | What's in it |
|---|---|
| 📁 [`brand/`](brand) | Everything the videos are made *from* |
| &nbsp;&nbsp;↳ [`noki-kit/`](brand/noki-kit) | Noki, Grandma and Grandpa: poses, bottles, rules, plus `Sayuri_s work/` (delivered videos' storyboard docs) |
| &nbsp;&nbsp;↳ [`brand-kit/`](brand/brand-kit) | Logo, product photos, brand brief, signs |
| 📁 [`videos/`](videos) | Every video project (the source that renders the MP4s) |
| &nbsp;&nbsp;↳ [`noki-shorts/`](videos/noki-shorts) | The 9-second Noki series, numbered `1-8am-lecture`, `2-grandmas-house`, … and `_shared/` (the engine) |
| &nbsp;&nbsp;↳ [`3d/`](videos/3d) | Six 3D videos made with Bob (previews so far). Previews and all working files: release `3d-working-files` |
| &nbsp;&nbsp;↳ [`one-offs/`](videos/one-offs) | Standalone ads: trick-or-treat, cotton mouth, the first Nokkomo ad |
| &nbsp;&nbsp;↳ [`ai-experiments/`](videos/ai-experiments) | Early AI / old-penguin experiments (not used for new work) |
| 📁 [`workflow/`](workflow) | The automation: idea → video → brand check → deliver → post. Start at [`workflow/README.md`](workflow/README.md) |
| 📁 [`templates/`](templates) | Ideas for reusable video templates (not built yet): a shared frame plus a pattern library, or a shared frame plus a custom sequence |
| 📁 [`docs/`](docs) | [`decisions.md`](docs/decisions.md) (every workflow decision, dated, with the reason) and other Nokkomo documents |
| 📄 [`CLAUDE.md`](CLAUDE.md) | The brand, character and workflow rules every video follows (current state only) |
| 📁 `.claude/skills/` | The Claude skills that run the workflow (`noki-auto`, `noki-approve`, …) |

## Not in the repo
- **MP4 videos** (too big to commit): finished ones are in Releases and in the Noki kit's Google Drive folder; OneDrive keeps only unposted ones, in `Noki videos/Not posted yet/`.
- **Raw phone footage** (`uploaded vids/`) and **credentials**: PC only.

