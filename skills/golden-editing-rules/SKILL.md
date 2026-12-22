---
name: golden-editing-rules
description: "GOLDEN EDITING RULES — a gated system for every video Claude edits. Use on \"Golden Editing Rules\", \"golden rules\", \"the gate system\", \"3-gate system\", and on any request to make, edit, cut, retime, sync, caption, dub, or re-render a video. Enforces a story check, then three gates (clean audio -> scene movement -> motion graphics + SFX + music), each QA'd before the next opens, with Claude Code as builder, Remotion as renderer and WhisperX as the listener that supplies word-level timings. Every SFX pass runs a find -> search -> listen -> place stack, because Claude cannot hear."
---

# GOLDEN EDITING RULES

A video made with AI usually fails on small things: a beat 200 ms off its word, the same pop on
every cut, every pause the same length, a caption 30 px off the rail. None of these is hard to
fix. They get missed because nothing forces a check. This skill forces the checks.

## Where it comes from

The gate structure is from Ryan (AI Content Automations), *"I Made This Talking Head Video Using
Only Claude & Remotion"* — https://www.youtube.com/watch?v=_j4hpjeS5Wo. The pacing rules are from
Sayeef Ahmed (see `malice-pauses`). Everything else is what went wrong on real client edits and
how it got fixed.

## Roles — never mix them up

| Tool | Role |
|---|---|
| **Claude Code** | the builder / editor — writes the composition, does the edit |
| **Remotion** | the renderer — code-driven video instead of dragging clips on a timeline |
| **WhisperX** | the listener — word-level timestamps and dead-air detection |

## The rule that makes it work: GATED WORKFLOWS

Gates run strictly in order. **A gate does not open until the previous one passes QA.** Ryan's
point: if the audio cleanup isn't perfect, everything timed against it is off. Never start
gate 2 "to save time".

### Gate 0 — Story check (script only, before any audio)

1. **Makes sense.** Every sentence and every point finishes.
2. **Setup → payoff → next question.** Before each answer, say why it matters. Right after the
   answer, open the next question; attention dips when a paid-off point lingers. The biggest
   payoff stays for the end.
3. **Cut the repeat.** Two neighbouring lines or clips with the same information or emotion
   weaken each other. Remove one, even if both are good.
4. **Reuse what worked.** Take the structure from the channel's own best videos.

**Locked scripts** (client / team / word-for-word reference ads): do not rewrite. Flag what the
check found and let the user decide.

### Gate 1 — Clean audio (nothing visual happens yet)

1. Run WhisperX for word-level timings.
2. Remove misspoken words and tighten dead air **by ratio, never to one fixed length** (see
   `malice-pauses`). Output: one clean file every later gate is timed against.
3. **QA before gate 2:** re-run the word pass on the cleaned file. Word timings continuous, no
   word clipped, every cut point in silence — not mid-phoneme. Report the removed ranges.

Hard rules learned here:
- Plain Whisper drifts **80–380 ms** on word starts. Not accurate enough to sync to. WhisperX
  forced alignment lands within ~20 ms, with a confidence per word.
- **Timings from WhisperX, numbers from the written script.** Speech recognition mangles prices
  and numbers; never copy them from the transcript.
- Any beat more than **100 ms** off its word is a bug, not polish.

**Pacing = contrast, not speed.** If every pause is the same length, a perfectly synced video
still feels flat. If your gate-1 script caps pauses at one length, replace the cap with a ratio:

```python
K = 0.71                                  # lower = tighter; 1.0 = natural pauses
keep = max(min(ln, 0.12), ln * K)         # was: if ln > MAXP, cut down to MAXP
if ln - keep > 0.02:
    cuts.append((mid - (ln - keep) / 2, mid + (ln - keep) / 2))
```

- 2-3 deliberate holds per video, at least 2x the normal pause, before the key line / reveal / price.
- Lists: short equal pauses, then one clearly longer pause before the conclusion.
- QA: `python3 ../malice-pauses/scripts/pause_check.py VO.wav`. Aim for 60% or less "within 35%
  of the median" and 2+ holds; over 70% = flat, redo.

### Gate 2 — Scene movement

Only the framing choreography, matched to the cleaned audio. Three base scenes cover most
talking-head edits:

- **speaker glides left** — frees the right side for text
- **speaker glides right**
- **speaker takeover** — full-screen talking head, no overlay

A full **B-roll takeover** is the fourth option when the script calls for it.

**QA before gate 3:** every scene change lands on a WhisperX word start, and the speaker never
collides with a zone a later overlay will use.

### Gate 3 — Motion graphics, then SFX, then music

Never earlier. This gate decides **how each spoken idea is shown**: a price → a moving graph; a
sports moment → paper-cutout style; a serious documentary → slower, dramatic.

The retention principle: the viewer should *see* the thing at the same moment they *hear* it.
So every meaningful spoken beat gets a matching visual, and every visual lands on its word.

Captions: optional for YouTube long-form, **required for Shorts / Reels.** Match the spoken
language — Hinglish audio gets Hinglish captions, never a translation.

### Gate 3b — The SFX stack (Claude cannot hear, so no SFX goes in by guess)

1. **Find the moments.** List every moment that could use a sound, with timestamp + label, each
   on a real word start. Only where a sound adds something: things appearing or disappearing,
   text pops, transitions, clicks, emphasis. Skip what the voice or music already covers.
2. **Search.** Your own sound library first. For gaps, Openverse (api.openverse.org, no key):
   3 candidates per moment, ≤ 2 s, **CC0 / public domain for paid ads**, log every licence.
3. **Listen and pick — [Earshot](https://github.com/Leonxlnx/earshot).** Rank every candidate
   against what the moment needs. Reject anything that doesn't match the picture, has noise,
   clipping or a long silent tail, or sounds cheap / stock. None pass → make one and check it too.
4. **Place and mix.** SFX always under the voice (5–10 dB below the VO around the hit, peaks
   ≤ −3 dBFS). Vary the sounds. Two moments < 0.5 s apart → keep the stronger. A moment that
   doesn't need a sound stays empty. **Less is better than cluttered.**
5. **QA:** a timeline of the final mix proves every cue landed, nothing doubles, nothing shares
   a frame. Say what was measured, not "I listened", and name the cues the user should check by ear.

## Review gate before delivering (non-negotiable)

A successful render is not a reviewed edit.

1. **Watch it** — pull frames and actually look at them.
2. **Re-check every beat** against the WhisperX table. Over 100 ms → fix.
3. **Count the SFX.** A ~23 s ad wants roughly 5–6 cues, one per real beat — not one every 2 s.
   **Never two SFX on the same frame** (it can push the mix louder than the voice).
4. **Measure alignment, don't eyeball it.** Stacked overlays share one rail; one element off it
   (a 34 px indent) is a bug.
5. **Sample the same region across many frames.** Parallel render workers can lay a page out
   differently between frames; pin explicit sizes.
6. **Watch it back to back with the reference.** If ours feels flatter, go back to Gate 1 pauses.

**Minor details make up the videos.** A 100 ms drift, a missing space and a 30 px indent are bugs.

## Needs

WhisperX (Python 3.10–3.12 venv; `--device cpu` on Apple Silicon), Remotion, ffmpeg (a build with
`drawtext` / `libass` for captions), Earshot for listening. Optional: a local SFX library.
