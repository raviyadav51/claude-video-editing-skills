# Claude Video Editing Skills

Claude Code skills for editing videos that don't look AI-edited.

I'm a video editor (3+ years). These skills come from real edits for real clients: every rule in
here is something that went wrong once, got noticed, and got fixed. Most AI video tools can make
*a* video. The hard part is the last 10 %: pacing, pauses, sound, caption timing, the small
details a viewer feels but can't name. That's what these skills check.

## The skills

### Tools (code included, ready to run)

| Skill | What it does |
|---|---|
| [**blur-1x1**](skills/blur-1x1) | Turns a finished 9:16 video into a 1:1 square with a Gaussian-blur background, in one command. No re-render, no re-layout, nothing cropped, audio untouched. A 2-minute video takes ~13 s. |
| [**malice-pauses**](skills/malice-pauses) | Pacing pass built on pause **contrast**: scales every pause by one ratio, adds 2-3 deliberate holds before key lines, and measures whether the result still feels flat. |
| [**higgsfield-api**](skills/higgsfield-api) | `hfapi`, a small CLI for Higgsfield's pay-per-use API: free dry runs with cost estimates before anything paid, auto-upload of local files, a spend ledger, crash-safe resume. |

### Systems (how Claude should edit)

| Skill | What it does |
|---|---|
| [**golden-editing-rules**](skills/golden-editing-rules) | A gated editing system: story check → clean audio → scene movement → motion graphics + SFX + music. Each gate is QA'd before the next opens, with hard numbers (beats within 100 ms of their word, SFX under the voice, a review pass before delivery). |
| [**old-editing-skills**](skills/old-editing-skills) | The lighter stack (HyperFrames, video-use, Remotion, Premiere MCP) for quick edits, kept as a peer of the gates. |
| [**wv-sig**](skills/wv-sig) | One name that routes writing and video requests to the right skill in a 5-skill bundle. |

### Pipelines (workflow + lessons; runner code not published yet)

| Skill | What it does |
|---|---|
| [**clay-chain**](skills/clay-chain) | Script → 30-40 s claymation dialogue video on chained Seedance shots, with drift-free base frames, per-shot QA and a colour lock so the shots look like one scene. |
| [**ad-chain**](skills/ad-chain) | Reference ad → analysed formula → new script → generated shots → story review → edited ad in 9:16 and 1:1, with two human review gates and a cost gate before anything paid. |

## Install

Copy (or symlink) the skills you want into your Claude Code skills folder:

```bash
git clone https://github.com/raviyadav51/claude-video-editing-skills.git
cd claude-video-editing-skills
mkdir -p ~/.claude/skills
cp -R skills/blur-1x1 skills/malice-pauses skills/golden-editing-rules ~/.claude/skills/
```

Then ask Claude for it by name, for example *"make a 1:1 of this with blur-1x1"* or
*"run Malice Pauses on this VO"*.

**Needs:** `ffmpeg` + `ffprobe` (on macOS, Homebrew's `ffmpeg-full` for caption filters),
Python 3 with `numpy`. The systems also use [WhisperX](https://github.com/m-bain/whisperX),
[Remotion](https://www.remotion.dev) and [Earshot](https://github.com/Leonxlnx/earshot).

## Credits

- Gate structure in Golden Editing Rules: Ryan (AI Content Automations),
  [*I Made This Talking Head Video Using Only Claude & Remotion*](https://www.youtube.com/watch?v=_j4hpjeS5Wo).
- Pacing ideas in Malice Pauses: Sayeef Ahmed (Malice The Editor),
  [*how i edited a video with 7.2M views*](https://www.youtube.com/watch?v=UR6TqSlV7cI).

## License

MIT — see [LICENSE](LICENSE).
