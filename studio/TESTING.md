# Verification report — 2026-11-23

**Result: 80 automated tests passed on Linux. Live publishing is not yet verified.**

Command, run from `studio/` after installing the pinned npm dependencies and FFmpeg:

```sh
python -m unittest discover -s tests -v
```

Python compilation and JavaScript syntax checks also passed. HyperFrames telemetry remains disabled in child processes.

## What was exercised

| Area | Verification |
|---|---|
| Dashboard API workflow | Real local HTTP: MP4 upload → review → schedule → reschedule → cancel → Drive archive, with background-job completion checked at each step |
| Cloudinary wire format | Multipart file bytes, signed uploads, signed array parameters, escaped Unicode captions/context, Basic-auth reads, pagination, explicit tag replacement, and readback of saved dates |
| Queue failures | Missing assets, stale local state, old public IDs, occupied dates, competing requests/computers, ignored updates, lost upload responses, and uncertain outcomes |
| Google Drive wire format | Desktop OAuth PKCE/state, token refresh and 401 recovery, shared-drive flags, folder permissions, chunked resumable uploads, partial acknowledgements, 503 recovery, lost completion responses, expired sessions, and retrying a saved session |
| Archive identity | Exact checksums and sizes, correct destination folder, a changed render of the same size, and persistence of verified archive details into the original run record |
| Media | Real FFmpeg/FFprobe uploads, invalid-file cleanup, trimming/cropping/audio conversion, version restoration, fast-start remuxing, and independent Reels preflight |
| HyperFrames | Real SDK element editing and the existing brand checker's pinned-CLI integration; the earlier implementation also produced and previewed a real HyperFrames MP4 |
| Generation completion | A controlled agent exercises missing/incomplete manifests, duplicate/existing IDs, review mode, and holding automatic-mode output without recorded visual review |
| Local API boundaries | Origin/Host/token checks, private state, path and symlink restrictions, ranges, invalid JSON types, credential replacement, and CSV escaping |
| Browser | The real dashboard connection-check button and its persisted failure/unverified reports; no application JavaScript errors observed |

The Cloudinary and Google endpoints above were represented by loopback HTTP emulators. Only the network boundary is redirected: the production request serialization, signing, queue logic, byte transfers, and response handling run normally. These tests do **not** authenticate to production accounts or prove Make has published a post.

## Bugs addressed

- Queue mutations now read Cloudinary back before reporting success, including rescheduling and cancellation.
- Posting-date changes explicitly replace tags and disable the earlier date before updating metadata. Interrupted changes remain uncertain until refreshed.
- Scheduling checks date tags created outside the dashboard, detects competing writes, and removes only its own conflicting queue entry.
- A previous queued/published run with an older public-ID format cannot silently be uploaded again.
- Refresh reconciles missing queue assets and malformed date metadata without falsely claiming a successful post.
- Queue operations, refresh, and synchronous detail/credential updates use consistent mutation locking.
- Caption preflight accounts for Cloudinary's 1,024-character contextual-metadata limit, including the account mention.
- Uploaded videos are checked against media limits before cloud requests. Publish copies are remuxed for fast start with edit lists disabled. Clip conversion normalizes encoding, frame rate, width, and audio.
- Drive archives use checksums, destination, and exact render identity, rather than file size alone.
- Drive upload sessions persist across retries, honor acknowledged byte positions, and verify completed bytes before marking an archive complete.
- OAuth uses PKCE and single-use state; replacing the client clears the previous authorization. Authorization-code callbacks are excluded from request logs.
- A newly entered Cloudinary connection is tested before saving, takes precedence over an older environment setting, and clears publishing confirmation when changed.
- Changing the Make scenario URL clears its earlier confirmation. The dashboard offers a read-only service-connection report.
- Incomplete generation batches and existing video IDs cannot be reported as successful new output.
- Fractional video timestamps no longer conflict with the editor form's input step.

## Live checks still blocked

| Service | Current evidence / remaining requirement |
|---|---|
| Cloudinary | No connection credentials in this test environment. Real account reads, actual upload acceptance, and queue mutations remain unverified. |
| Google Drive | No app OAuth client/tokens or destination configured here. Live authorization, upload, permissions, and checksum responses remain unverified. |
| Make / Instagram | The repository documents the scenario, but a link alone does not expose its enabled schedule, account connections, or execution history. No test post was published and Make's **Run once** was not used. |
| ChatGPT / Codex | Login status succeeded. A minimal real execution test failed before contacting the model because this managed environment's Codex state directory is read-only. Generation must be tested on a writable user installation with the full project assets. |
| Claude Code | Not installed or authenticated in this environment. Its live account flow and generation remain unverified. |
| Windows / macOS | Launchers and path handling are supplied; this execution environment is Linux, so native platform execution remains unverified. |
| University portal | Platform/access and week definition are still missing. Automatic submission is not implemented. |

## Finish account verification on the user's computer

1. Pull the updated repository and launch the dashboard with `Start Studio.cmd` on Windows or `Start Studio.command` on macOS. Install the listed local prerequisites if needed.
2. Configure the generation account, Cloudinary, Google Desktop OAuth client, and writable Drive destination in **Computer setup**.
3. Click **Run connection checks**. These are real account reads and do not upload or publish anything. Read the per-service result rather than treating a saved connection as a completed integration test.
4. Inspect Make's enabled Pacific schedule, Cloudinary/Instagram connection health, and actual latest History result. Confirm its post-success step removes the dated posting tag.
5. Archive an intended real video, verify its Drive playback, then schedule that reviewed video for its intended date. Verify the actual Cloudinary tags/context and Make History/permalink after publication. Never put a dummy test video in the production posting queue.

## Primary API references checked

- [Cloudinary upload/context limits](https://cloudinary.com/documentation/image_upload_api_reference)
- [Cloudinary tag replacement](https://cloudinary.com/documentation/image_upload_api_reference#tags)
- [Cloudinary context deletion semantics](https://asset-management.mcp.cloudinary.com/)
- [Google desktop OAuth and PKCE](https://developers.google.com/identity/protocols/oauth2/native-app)
- [Google Drive resumable uploads](https://developers.google.com/workspace/drive/api/guides/manage-uploads)
- [Google shared-drive support](https://developers.google.com/workspace/drive/api/guides/enable-shareddrives)
- [Meta Reels specifications](https://developers.facebook.com/documentation/instagram-platform/instagram-graph-api/reference/ig-user/media)
