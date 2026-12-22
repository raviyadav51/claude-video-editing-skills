---
name: blur-1x1
description: "BLUR 1:1 — turn any finished 9:16 video into a 1:1 square with the Gaussian blur method, in one command, straight from the final export. Use when the user asks for a square version: \"1:1 version\", \"square version\", \"1x1\", \"Gaussian blur wala\", \"1:1 bana\", \"1:1 mein convert kar\". Never rebuild or re-lay out the video for 1:1 unless the user asks for that in words."
---

# BLUR 1:1

Most people make a square version by going back to the project and re-laying out the whole
edit. That means a second render, a second round of checks, and new mistakes. This skill skips
all of that: it takes the **finished** 9:16 and puts it in the middle of a blurred copy of itself.

About 13 seconds for a 2-minute video on an M-series Mac.

## Do this

1. Take the **finished 9:16**: captions, music, SFX and end card already in it.
2. Run:

```bash
python3 scripts/blur_1x1.py "VIDEO_9x16.mp4" --to "DELIVERY FOLDER"
```

   Several files can go in one command. Without `--to` the output lands beside the source.
   Options: `--size 1080` (output side), `--sigma 40` (blur), `--dim 0.04` (how much darker the sides are).
3. The script must print `OK` (1080x1080, same frame count, audio present). Look at 3-4 frames,
   including the end card.
4. Deliver it next to the 9:16.

## The look

- The full 9:16 stands in the middle, 608 px wide, nothing cropped.
- The sides are the same video, scaled to fill, Gaussian blur sigma 40, 4 % darker.
- Audio is copied, not re-encoded, so loudness and sync cannot change.

## Rules

- No re-render from the project, no new layout, no AI outpainting, no cropping of the main picture.
- Captions ride inside the fitted video. Never burn a second caption layer on the 1:1.
- If the 9:16 changes later, convert the new 9:16 again. Do not patch the old 1:1.
- Old files are never overwritten. A taken name gets `_2`, `_3` ...
- HDR sources are refused (convert to SDR first, or the colours shift).
- Do not ask which method. Only a direct request for another layout changes it.

## Needs

`ffmpeg` + `ffprobe` on PATH (or Homebrew's `ffmpeg-full`, which the script prefers if installed).
