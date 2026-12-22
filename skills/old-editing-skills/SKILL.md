---
name: old-editing-skills
description: "OLD EDITING SKILLS — the lighter, pre-gates video stack, kept as a peer of Golden Editing Rules. Use on \"OLD editing skills\", \"old editing\", \"purana system\", \"old stack\". Routes to HyperFrames as the default framework, video-use for transcript-driven cutting, media-use for assets, remotion-motion-graphics for motion design, and the Premiere Pro MCP for real timeline work. Use this INSTEAD OF the three-gate Golden Editing Rules when the user names it — this stack does not run the gates."
---

# OLD EDITING SKILLS

The stack used before Golden Editing Rules existed. It's faster and looser, and still the right
choice for quick edits and for projects already built on it. Kept as it is, on purpose.

## Precedence

- User says **"OLD editing skills"** → use this file. **Do not run the gates.**
- User says **"Golden Editing Rules"** → that skill, gates enforced.
- User says **neither** → default to `golden-editing-rules`.
- Working inside an **existing** project built on this stack → stay on it unless asked to move.

## What's in it (all public skills / tools)

| Piece | What it's for |
|---|---|
| **HyperFrames suite** (`hyperframes` + `-core` `-animation` `-keyframes` `-creative` `-audio` `-cli` `-registry`) | default composition framework; HTML compositions, timing, tracks, render |
| **`video-use`** | transcript-driven cutting, filler / dead-space removal, per-segment grading, 30 ms audio fades at cuts |
| **`media-use`** | BGM, SFX, images, icons, logos, voices, LUTs — resolved into frozen local files + a ledger |
| **`remotion-motion-graphics`** | Remotion components, easing / spring presets, anti-"generic AI video" rules |
| **Workflows** — `talking-head-recut`, `motion-graphics`, `embedded-captions`, `general-video` | timed overlay cards over untouched footage; short motion-first pieces; caption burn-in |
| **Premiere Pro MCP** | real timeline work when the edit has to end up in Premiere |
| **`/watch`** | reviewing a reference video or a render |

## Machine traps worth knowing

- **ffmpeg on macOS:** plain Homebrew `ffmpeg` can be a slim build with no `libass` /
  `libfreetype`, so `drawtext`, `subtitles` and `ass` filters don't exist and caption burns fail.
  Install keg-only `ffmpeg-full` and put `/opt/homebrew/opt/ffmpeg-full/bin` first in PATH.
  Verify: `ffmpeg -filters | grep drawtext`. `drawtext` needs colons escaped (`00\:00`).
- `video-use` helpers run with `uv run python helpers/...`, not bare `python3` (system Python is
  PEP-668 locked).
- Refresh HyperFrames skills with `npx hyperframes skills update [name...]`, not `npx skills add`
  (that installs all of them non-interactively).
- No ImageMagick? Build contact sheets with `ffmpeg -i %03d.jpg -vf "scale=W:H,tile=3x3"`.

## What still applies even here

- Captions match the spoken language — Hinglish audio gets Hinglish captions, never translated.
- A successful render is not a reviewed edit — watch it before delivering.
- Timings from real word starts, numbers from the written script.
