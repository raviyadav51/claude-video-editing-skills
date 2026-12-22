---
name: wv-sig
description: "W&V_SIG (Writing N Video skill group): one name that routes writing and video requests to the right member of a 5-part bundle (i-have-adhd, humanizer, OpenMontage, marketing-skills, Anthropic document + example skills). Use on \"W&V_SIG\", \"WV SIG\", \"wv-sig\", \"Writing N Video skill\", \"W&V bundle\". Picks the member that fits and says which one it used."
---

# W&V_SIG: Writing N Video skill group

When the user says "W&V_SIG", pick the member below that fits the request, load it, and name it
in one line before starting. Install the members first (links in the main README).

## The 5 members

| # | Member | Use it for |
|---|---|---|
| 1 | i-have-adhd | Shapes every reply: action first, numbered steps, no tangents. |
| 2 | humanizer | Removing AI tells from text the user already has: captions, scripts, posts, emails. |
| 3 | OpenMontage | Agentic video production: explainers, stock-footage montages, character animation. |
| 4 | marketing-skills | Copy, ad creative, social, ASO, CRO, pricing, launch, SEO, emails. |
| 5 | Anthropic skills (`document-skills`, `example-skills`) | docx / pdf / pptx / xlsx files; frontend-design, canvas-design, skill-creator. |

## Routing

1. **Writing new copy:** `marketing-skills:copywriting` (pages), `marketing-skills:ad-creative`
   (ads), `marketing-skills:social` (posts), `marketing-skills:emails` (sequences).
2. **Fixing copy the user already has:** `marketing-skills:copy-editing` for structure, then
   `humanizer` as the last pass.
3. **Video through OpenMontage:** read its `AGENT_GUIDE.md` first and follow its pipeline
   routing. Free tools only (Piper TTS, Archive.org / Wikimedia footage, Remotion, HyperFrames)
   until the user adds API keys. Never fire a paid generation they didn't ask for.
4. **Documents or decks as files:** the matching `document-skills:*` skill.
5. **Design, art, or building a new skill:** the matching `example-skills:*` skill.

If a request fits none of the 5, say so in one line and use the normal skill for it.
Client edits keep running on `golden-editing-rules`; OpenMontage only when the user picks it.
