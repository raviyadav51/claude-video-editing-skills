---
name: higgsfield-api
description: "HIGGSFIELD API — generate images and video through Higgsfield's pay-per-use API with the bundled `hfapi` CLI, kept 100% separate from the Higgsfield MCP connector / web-app subscription. Use when the user says \"Higgsfield API\", \"API se\", \"hfapi\", \"pay per use\", or asks for a Higgsfield generation through the API. Read it before ANY Higgsfield generation to pick the route. The two routes never mix."
---

# HIGGSFIELD API (pay-per-use), never mixed with the MCP

Higgsfield has two separate wallets: the web-app / MCP subscription credits, and the API's
pay-as-you-go balance. Mixing them up wastes money and breaks asset ids. This skill keeps them apart
and puts a money gate in front of every paid call.

## Setup

```bash
# 1. put the CLI on your PATH
ln -s "$PWD/hfapi.py" ~/.local/bin/hfapi && chmod +x hfapi.py
# 2. store your key in the macOS Keychain yourself (never paste it into a chat)
security add-generic-password -U -a "$USER" -s higgsfield-api -l "Higgsfield API key" -w
#    paste KEY_ID:KEY_SECRET at both prompts
# 3. check it
hfapi check
```

Outputs and the spend ledger go to `$HFAPI_HOME` (default `~/hfapi`).

## The two routes

| | MCP / web-app route | API route (this skill) |
|---|---|---|
| Claude calls it with | the Higgsfield MCP connector tools | `hfapi` in Bash, nothing else |
| Login | OAuth to your workspace | `KEY_ID:KEY_SECRET` in Keychain item `higgsfield-api` |
| Money | subscription credits | API pay-as-you-go balance (console.higgsfield.ai) |
| Outputs | Higgsfield web library | `$HFAPI_HOME/outputs/<date>/HFAPI_*` + `ledger.csv` |

## Hard rules

1. **Route choice.** "API se" / "Higgsfield API" / "hfapi" = API route. "MCP se" / "credits se" =
   MCP route. If the user names neither, ask "API or MCP?" before every generation. Never switch
   routes on your own, and never fall back to the other route when one fails. Report and ask.
2. **On the API route, don't touch the MCP connector** (no generate, upload, media or preset tools).
3. **No cross-account ids.** MCP media / job / soul / voice ids don't exist on the API account.
   To reuse an old asset, pass the local file as `"@/abs/path"`.
4. **Money gate.** Always dry run first (no `--yes`), show the user the endpoint, key params and
   cost, and submit with `--yes` only after they say yes. For batches, show each item and the total.
   Never retry a paid submit in a loop.
5. **The key stays out of chat.** Never print, echo or read back the key. If it's missing or
   rejected, give the user the Keychain command from `hfapi check` to run themselves.
6. **After every paid run**, report the files and the cost. The ledger row is written automatically.

## Commands

```bash
hfapi check                                              # free: is the key accepted?
hfapi run <endpoint> --json-file p.json                  # free dry run: uploads @files, shows cost
hfapi run <endpoint> --json-file p.json --yes --name shot1 --out "<project>/assets/hf"   # PAID
hfapi collect <request_id>                               # resume / download a request (also after a crash)
hfapi status <request_id> | hfapi cancel <request_id>    # cancel works only while queued
hfapi upload FILE                                        # public URL usable as model input
hfapi ledger                                             # spend summary + recent rows
```

- Put params in a JSON file whenever the prompt has quotes or Hinglish (no shell-quoting bugs).
- Any non-prompt value `"@/abs/path"` is uploaded automatically. mp3/m4a → wav, mov/webm → mp4,
  heic → png. Uploads are cached for 12 h.
- Video takes minutes: run `--yes` in the background, or `--no-wait` then `hfapi collect <id>`.
  The API caps concurrent requests (docs example: 4).
- The console dashboard is the source of truth for balance; the API has no balance endpoint.

## Picking a model

Endpoint ids and param names differ between models (`image_url` vs `image_urls`, `sound` vs
`generate_audio`). Before using an endpoint the first time, look it up in Higgsfield's docs:
https://docs.higgsfield.ai/docs/llms-full.txt. Always compare dry-run estimates — the cheapest
model is often not the one you'd guess.

Useful ones (as of late 2026): Soul 2 for cheap stills, Seedance 2.0 image-to-video and
reference-to-video (talking avatar lip-synced to supplied audio), Kling 3.0, Wan 2.7
(image + driving audio). The API has no text-to-speech: make voice lines in ElevenLabs and pass
the file as `@path`.

## Facts

- Auth header `Authorization: Key KEY_ID:KEY_SECRET`, base `https://api.higgsfield.ai`. Estimates
  are free (`POST /estimate/<endpoint>`).
- Failed, nsfw and canceled-while-queued requests aren't charged. Outputs stay online ≥ 7 days;
  hfapi downloads them right away.
- Errors: 401 bad key · 403 balance empty · 404 model not on this account · 422 bad params ·
  400 bad params or concurrency cap · 423/503 model blocked or down.
