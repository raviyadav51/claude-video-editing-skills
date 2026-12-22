---
name: clay-chain
description: "CLAY CHAIN — script-to-claymation dialogue video on the Higgsfield API: character sheets -> location sheet -> first frame -> Seedance shot 1 -> drift-free last frame -> shot 2 ... up to 6-7 shots, 30-40 s total, with a cost gate before every paid step. Use when the user hands over a two-person dialogue script for a clay / claymation video, or says \"clay chain\", \"clay video bana\", \"script se video\", \"chained Seedance\". Read it before writing any spec or spending anything."
---

# CLAY CHAIN: script → claymation dialogue video

> **Status:** this is the workflow and the hard-won rules. The runner code is not published yet.
> The method works with the `higgsfield-api` skill and any script that follows the steps below.

The problem it solves: image-to-video models generate one clip at a time, and when you chain
clips (last frame of shot 1 → first frame of shot 2) the characters, colours and framing drift
a little every shot. By shot 5 it looks like a different film. This pipeline keeps a 30-40 s,
6-7 shot dialogue looking like one continuous scene.

## Rules

- **Money:** dry runs are free. Show the user the plan + cost and get a yes before any paid
  step. Never re-generate, or swap model / duration / resolution, without asking. In-progress
  jobs can't be cancelled.
- **Content:** one female + one male speaker. A scenario line in the script is an on-screen
  card, not spoken. NO text anywhere in the picture (blank signs, blank price tags).
- **Audio:** never name music in a prompt. Subtle natural SFX are fine, always under the voices.
- **Gates:** look at every sheet and the first frame yourself before the next paid step. A bad
  frame costs one image; a bad video costs ~$2-3.

## Steps

1. Read the script. Count lines, speakers, genders.
2. Write the spec: character looks (sheet prompts), location sheet (2x2 grid), first-frame prompt
   (refs in order: 1 = her, 2 = him, 3 = location), the video prompt blocks
   (header / shot / voices / listening / audio / no-text) and the shots.
3. **Shot split:** 2 lines per shot (the last one alone if odd). Duration = talk + 0.4 s head +
   0.4 s tail, rounded UP to whole seconds, where talk = syllables / 4.9 + 0.25 s per sentence
   break + 0.4 s per speaker turn (measured on Seedance). Seedance 2.0 takes 4-15 s.
4. Plan + cost → the user's yes.
5. Sheets (3 in parallel, ~30 s) → check. First frame (~40 s) → check.
6. Shot N (~5 min each, run in the background). After download: QA, then build the next base
   frame from the **exact** last frame with colour drift removed and model bias pre-compensated.
   Never feed a raw last frame.
7. **QA per shot:** words heard vs script, first word, gaps, background-bed level vs speech
   (catches unwanted music), per-line pitch (catches the wrong character speaking). A QA fail
   stops the chain; show the user before continuing.
8. **Assemble:** grade every frame onto the locked look (ProRes per shot, audio cut to the frame
   count), then a review join. Trims, speech bubbles and captions are a separate edit step.

## Camera angles inside a chain

Seedance image-to-video takes one image, so angle changes happen INSIDE each clip with hard
cuts: every shot opens on the chained master wide, cuts to a closer angle for one line, and
returns to the master wide for the last ~0.7 s.

- Closer angles from the SAME side as the master; no reverse angles (the model can't see the room).
- Always say "whole head and face in frame" for a close angle; "low-angle medium shot" gave a
  legs shot and a headless torso.
- If a clip ends off the wide, the next base is its last master-wide frame.
- Audio prompt: say "VOICES PLUS REAL SOUND EFFECTS, AND NO MUSIC", list the SFX, give timed SFX
  cues inside the lines, and ban only music. A long list of banned sounds makes Seedance silent.

## Known model behaviour (Seedance 2.0)

- The chain only holds if the camera stays on the same framing: a locked-off wide two-shot. A new
  angle from the previous last frame gives a hard cut (~6 frames in) or an orbit move. For a real
  angle change, build a new base frame from the sheets.
- Each clip's audio runs ~0.05 s longer than its video: trim audio to the frame count before joining.
- End every shot on a still hold (mouths closed) so the extracted last frame is clean.
- Seedance re-grades each clip in its first ~1 s (cooler, darker) and the settled look drifts shot
  to shot, so even a clean base frame leaves a colour pop at every join. The colour-lock assemble
  step fixes it (measured: a +6.7 warmth jump down to +0.8).
- Keep each shot's opening to a look or a smile. A prop action there ("picks up a mango") delays
  the first word to ~1.2 s; put actions inside the line's delivery instead.
- Voices drift between clips; in the edit, re-voice the drifted lines in ElevenLabs.
