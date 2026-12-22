---
name: malice-pauses
description: "MALICE PAUSES — a pacing pass built on pause contrast instead of speed. Use on \"Malice Pauses\", \"malice pacing\", \"malice pause laga\", or when a video feels flat, robotic or monotone although the sync is right. Scales every pause by one ratio, adds 2-3 deliberate holds before the key lines, checks setup -> payoff -> next question, and proves the contrast with numbers. Works on any clean voice-over or raw talking-head video, and as the pacing step inside Golden Editing Rules Gate 1."
---

# MALICE PAUSES

Based on Sayeef Ahmed (Malice The Editor), *"how i edited a video with 7.2M views"* —
https://www.youtube.com/watch?v=UR6TqSlV7cI. Turned into measurable rules and a tool.

**The idea:** all-fast or all-slow feels flat. A moment lands because the pauses around it are
different. Tighten pauses, but keep them relative to each other.

## The pause rules

1. **Scale, never cap.** Multiply every pause by one ratio. A fixed maximum (say "no pause over
   0.27 s") makes them all equal and kills the contrast.
2. **2-3 holds per video**, at least 2x the normal pause, right before the key line, the reveal
   or the price.
3. **Lists:** short, equal pauses between items, then one clearly longer pause before the conclusion.
4. **A line that must hit hard** gets almost no pause before it.
5. **Gaps between lines vary**, not 0.2-0.3 s everywhere.
6. **Teaching videos:** natural pauses (`--k 1.0`) plus ~1 s on each finished on-screen card.

## The story check that goes with it

- Say why the answer matters, give it, then open the next question at once.
- Two neighbouring lines with the same information or emotion: remove one.
- Locked scripts (client / team / word-for-word): flag it, don't rewrite.

## Run it

```bash
cd scripts
python3 pause_check.py VO.wav                                   # 1. before
python3 malice_pauses.py VO.wav VO_malice.wav --k 0.71 --hold 9.8=0.7 --hold 19.6=0.6   # 2. apply
python3 pause_check.py VO_malice.wav                            # 3. after
```

- **Pick the holds from the words,** not by ear: get word times (WhisperX or your project's
  timeline), find the key line, use the pause right before it. `--hold T=SEC` sets the pause at
  time T to SEC seconds.
- `--k`: 0.71 = tested default, 0.8 = calmer, 1.0 = only add holds.
- `VO_malice.wav.map.json` gives old → new time points. Move captions, beats and SFX cues through
  it, or re-time from a fresh word pass.
- **Target:** 60% or less of pauses "within 35% of the median", and 2+ holds. Over 70% = flat.
  Measured: Sayeef's own video 49%; one of my test voice-overs went from 74% to 52% after this
  pass. These limits come from a handful of videos; adjust them as more get measured.
- A voice whose pauses are already all alike stays alike when scaled. There the holds and the
  line gaps do the work, so add more of them.

## Which route for which video

| What you have | Do this |
|---|---|
| Voice-over project (Remotion, HyperFrames, etc.) | Run on the VO, re-time from it, re-render |
| Your own gate-1 script with a fixed pause cap | Replace the cap with the ratio snippet in Golden Editing Rules Gate 1 |
| Raw talking-head video | Run on the video itself; holds can only stay at their natural length |
| Lip-synced avatar (HeyGen etc.) | Run on the VO **before** lip-sync. A finished avatar clip = the raw video route |
| Finished video with music, SFX or captions baked in | Don't cut it. Go back to the project or the clean stems |

## Before delivering

1. Word pass on the new file: same words as before, none clipped.
2. Old and new `pause_check` numbers side by side.
3. Watch it back to back with the reference or the channel's best video.
4. Save as a new file; never overwrite the old version.

## Needs

`ffmpeg` on PATH, Python 3 with `numpy`. The input must be a clean VO (no music or SFX mixed in)
or a raw talking-head video.
