---
name: ad-chain
description: "AD CHAIN — end-to-end AI ad production: a reference ad (link, video or script) -> analysed -> formula extracted -> new script for your brand -> script review -> character + location sheets -> first frame -> chained Seedance shots with drift-free base frames -> story review -> voice fix if a voice drifted -> edit on the Golden Editing Rules gates (SFX, captions, music) -> 9:16 + 1:1 delivery. Use on \"ad chain\", \"ye ad replicate kar\", \"is ad jaisa bana\", or a Meta Ad Library / Instagram / YouTube ad link with a request to make a version for another brand."
---

# AD CHAIN: reference ad → your ad → edited ad

> **Status:** this is the workflow and the lessons from real runs. The runner code is not
> published yet. It builds on `clay-chain` (the shot chain), `higgsfield-api` (generation) and
> `golden-editing-rules` (the edit).

One request in, one finished ad out, with exactly two places where a human must say yes: the
script and the story. Everything paid sits behind a cost plan.

## Input

Any one of: a pasted script, a script file or link (Google Doc, .docx, .txt, .md, .pdf), a video
file, or an ad link (Instagram, Facebook, Meta Ad Library, YouTube). A script skips the video
intake: its look and shot design are read from the script.

## The flow, with its two gates

1. **Intake.** Video: build contact sheets and shot-cut frames, look at them, and transcribe.
   For Hinglish ads, transcribe in both `hi` and `en` and fix the wording from both.
2. **Analyse** → `analysis.md`: hook (first 3 s), beats with timestamps, characters, locations,
   the reference's real LOOK (live-action, 3D characters, 2D…), shot design per beat, length,
   how the product is revealed, CTA, and the formula in one line.
   **The reference's design rules the output.** Don't default to a house style.
3. **New script** → same formula and beats, your product. Polish lightly: a hook / CTA pass,
   then a humanizer pass, only where needed.
   - Every line is spoken ON CAMERA by a character (Seedance can't do an off-screen VO).
   - Product claims get a ✱ for the client to confirm.
   - A script handed over by the client or team is LOCKED: production notes only, no rewrite.
   - **GATE A — the user reviews the script.**
4. **Spec:** style written from the reference's look, character sheets, location sheets, scenes.
   One scene = one location (its own first frame); inside a scene the shots chain. Each gen
   ≤ 15 s. The one chain rule: a gen ENDS on the framing the next gen STARTS from.
   Every prompt gets a dry audio block (dialogue only: NO music, NO SFX — they would wreck the
   edit) and a no-text block. Show the cost plan; the user's yes is the money gate for the chain.
5. **Sheets → frame → shots.** Look at every sheet and frame before the next paid step and show
   them to the user. Shot 1 first, check its QA, then the rest. A QA stop pauses the chain.
6. **Compile** a colour-locked story review + a voice-drift check.
   **GATE B — the user reviews the story** (does it make sense, any hallucination). Fix what can be
   fixed for free (trims, a punch-in crop over a glitch) and re-show.
7. **Voice fix**, only if a character's voice drifted (pitch report flags >12 %, or a timbre change).
8. **Edit** on the Golden Editing Rules gates: trim each shot's silent head/tail from the QA word
   times, check every script word is there and every cut sits in silence; then SFX (~1 per real
   beat, 5-6 for ~25 s, never two on one frame), music bed ~-20 dB ducked under the voices,
   captions from the script text (no punctuation, balanced line splits), loudness ~-14 LUFS.
9. **Deliver** 9:16 as rendered + 1:1 with `blur-1x1`. Keep it simple.

## Learned on real runs — follow these

- **Hindi prompts: write the spoken text in Devanagari — English words too.** Seedance read Roman
  Hindi wrong (kamra → kamar, saaf → safi, kholo → khalo) and ElevenLabs gives Latin-script English
  a foreign accent. Captions can still be Roman / Latin; only the AUDIO text is Devanagari.
- **Wrong words or a drifted voice → regenerate the phrase, don't patch it.** Split each line at
  the actor's own pauses, generate each phrase to the actor's length (several seeded takes, at most
  ±10 % uniform stretch, no overlaps). Word-splicing and time-warping were tried and rejected: they
  sound broken. **Clean audio beats exact lips.**
- **Exact lips on top of clean audio:** a dedicated lip-sync pass (e.g. HeyGen lip-sync) on the
  close-ups. Test one two-face shot before doing all of them.
- **Listening in the edit:** ElevenLabs Scribe was more reliable than WhisperX for Hinglish;
  WhisperX large-v3 skipped whole lines even in 6 s chunks.
- **QA bugs worth knowing:** brand names get split into two words by transcription, Hinglish needs
  short chunks, count only real inserted words as extra words, and parallel processes must merge
  state, not overwrite it.
- First real numbers: intake on a 90 s ad ≈ 5 min; a 6-line, 25 s script planned at ≈ $9 of
  generation; the edit cut 2.79 s of dead air, kept 100 % of the words, landed at -14.4 LUFS.
