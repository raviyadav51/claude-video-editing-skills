#!/usr/bin/env python3
"""hfapi - a small CLI for the Higgsfield pay-per-use API.

Kept separate from the Higgsfield MCP connector / web-app subscription:
  key    macOS Keychain item "higgsfield-api" (KEY_ID:KEY_SECRET), read only by this script
  host   https://api.higgsfield.ai
  money  the API account's pay-as-you-go balance (console.higgsfield.ai), never the MCP credits
  files  $HFAPI_HOME (default ~/hfapi)  ->  outputs/<date>/HFAPI_*  +  ledger.csv

  hfapi check                            free   is the key accepted?
  hfapi estimate MODEL --json '{...}'    free   cost of one generation
  hfapi run MODEL --json '{...}'         free   dry run: uploads @files, shows cost, submits nothing
  hfapi run MODEL --json '{...}' --yes   PAID   submit -> wait -> download -> ledger row
  hfapi status ID | collect ID | cancel ID
  hfapi upload FILE                      prints a public URL usable as model input
  hfapi ledger [-n 20]                   spend summary + recent rows

Inside --json / --json-file, a value "@/path/to/file" is uploaded automatically
(mp3/m4a -> wav, mov/webm -> mp4, heic/tiff -> png are converted first).
"""
import argparse
import csv
import hashlib
import json
import mimetypes
import random
import re
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime
from pathlib import Path

BASE = "https://api.higgsfield.ai"
KEYCHAIN_SERVICE = "higgsfield-api"
import os
HOME = Path(os.environ.get("HFAPI_HOME", Path.home() / "hfapi")).expanduser()
LEDGER = HOME / "ledger.csv"
UPLOAD_CACHE = HOME / ".upload-cache.json"
BANNER = "[HIGGSFIELD API | pay-per-use key | NOT the MCP / subscription credits]"
UA = {"User-Agent": "hfapi/1.0"}
TERMINAL = {"completed", "failed", "nsfw", "canceled"}
UPLOAD_TYPES = {".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".png": "image/png", ".webp": "image/webp",
                ".gif": "image/gif", ".wav": "audio/wav", ".mp4": "video/mp4"}
LEDGER_COLS = ["time", "event", "model", "name", "credits_est", "usd_est", "prompt", "files",
               "request_id", "correlation_id", "out_dir"]
HINTS = {
    400: "bad parameters, or the concurrency limit is reached (wait for running jobs)",
    401: "key invalid or revoked - store it again in Keychain",
    403: "the API account balance is empty - top up at console.higgsfield.ai (not the MCP credits)",
    404: "model or request not available to this API account",
    422: "parameters failed validation - check the model's schema in models.md",
    423: "model temporarily blocked - try later",
    503: "model disabled or not ready - try later",
}
SETUP = ('Store your API key yourself (never paste it into chat):\n'
         '  security add-generic-password -U -a "$USER" -s higgsfield-api -l "Higgsfield API key" -w\n'
         'At both prompts paste KEY_ID:KEY_SECRET (the two values joined by a colon).')


class ApiError(Exception):
    def __init__(self, code, detail):
        super().__init__(f"{code}: {detail}")
        self.code, self.detail = code, detail


_key = None


def auth_header():
    global _key
    if _key is None:
        r = subprocess.run(["security", "find-generic-password", "-s", KEYCHAIN_SERVICE, "-w"],
                           capture_output=True, text=True)
        _key = r.stdout.strip()
        if r.returncode or ":" not in _key:
            sys.exit("No valid Higgsfield API key in Keychain.\n" + SETUP)
    return {"Authorization": f"Key {_key}"}


def request(method, url, body=None):
    if not url.startswith("http"):
        url = f"{BASE}/{url.lstrip('/')}"
    headers = {**UA, **auth_header(), "Accept": "application/json"}
    data = None
    if body is not None:
        data = json.dumps(body).encode()
        headers["Content-Type"] = "application/json"
    try:
        with urllib.request.urlopen(urllib.request.Request(url, data, headers, method=method), timeout=60) as r:
            raw = r.read()
            return (json.loads(raw) if raw.strip() else {}), r.headers.get("X-Correlation-ID", "")
    except urllib.error.HTTPError as e:
        detail = e.read().decode(errors="replace")
        try:
            parsed = json.loads(detail)
            detail = parsed.get("detail", parsed) if isinstance(parsed, dict) else parsed
        except ValueError:
            pass
        if not isinstance(detail, str):
            detail = json.dumps(detail, ensure_ascii=False)
        raise ApiError(e.code, detail) from None


def die(e):
    sys.exit(f"API error {e.code}: {e.detail}\n  -> {HINTS.get(e.code, 'unexpected error')}")


def api(method, url, body=None):
    try:
        return request(method, url, body)
    except ApiError as e:
        die(e)
    except urllib.error.URLError as e:
        sys.exit(f"Network error talking to {BASE}: {e.reason}")


def convert(p):
    """The API only takes jpg/png/webp/gif, wav and mp4 - convert anything else to one of those."""
    ext = p.suffix.lower()
    if ext in UPLOAD_TYPES:
        return p
    tmp = Path(tempfile.mkdtemp(prefix="hfapi-"))
    if ext in {".mp3", ".m4a", ".aac", ".ogg", ".opus", ".flac", ".aif", ".aiff"}:
        out = tmp / f"{p.stem}.wav"
        cmd = ["ffmpeg", "-v", "error", "-y", "-i", str(p), "-c:a", "pcm_s16le", str(out)]
    elif ext in {".mov", ".m4v", ".webm", ".mkv", ".avi"}:
        out = tmp / f"{p.stem}.mp4"
        cmd = ["ffmpeg", "-v", "error", "-y", "-i", str(p), "-c:v", "libx264", "-pix_fmt", "yuv420p",
               "-c:a", "aac", str(out)]
    elif ext in {".heic", ".heif", ".tif", ".tiff", ".bmp"}:
        out = tmp / f"{p.stem}.png"
        cmd = ["sips", "-s", "format", "png", str(p), "--out", str(out)]
    else:
        sys.exit(f"{p.name}: unsupported type - the API takes jpg/png/webp/gif, wav, mp4")
    if not shutil.which(cmd[0]):
        sys.exit(f"{p.name}: {cmd[0]} is needed to convert it to {out.suffix}")
    subprocess.run(cmd, check=True, capture_output=True)
    print(f"  converted {p.name} -> {out.name}", file=sys.stderr)
    return out


def upload(path):
    p = Path(path).expanduser().resolve()
    if not p.is_file():
        sys.exit(f"File not found: {p}")
    digest = hashlib.sha256(p.read_bytes()).hexdigest()
    cache = json.loads(UPLOAD_CACHE.read_text()) if UPLOAD_CACHE.exists() else {}
    hit = cache.get(digest)
    if hit and time.time() - hit["t"] < 12 * 3600:
        return hit["url"]
    src = convert(p)
    ctype = UPLOAD_TYPES[src.suffix.lower()]
    info, _ = api("POST", "files/generate-upload-url", {"content_type": ctype})
    # The presigned storage URL gets only the headers it asked for - never the API key.
    put = urllib.request.Request(info["upload_url"], src.read_bytes(),
                                 info.get("upload_headers") or {"Content-Type": ctype}, method="PUT")
    try:
        urllib.request.urlopen(put, timeout=600).close()
    except urllib.error.URLError as e:
        sys.exit(f"Upload of {p.name} failed: {e}")
    cache[digest] = {"url": info["public_url"], "t": time.time(), "file": str(p)}
    HOME.mkdir(parents=True, exist_ok=True)
    UPLOAD_CACHE.write_text(json.dumps(cache, indent=1))
    print(f"  uploaded {p.name}", file=sys.stderr)
    return info["public_url"]


def resolve(v, key=""):
    """Swap "@/path/file" values for uploaded public URLs (prompts are left alone)."""
    if isinstance(v, dict):
        return {k: resolve(x, k) for k, x in v.items()}
    if isinstance(v, list):
        return [resolve(x, key) for x in v]
    if isinstance(v, str) and v.startswith("@") and "prompt" not in key:
        return upload(v[1:])
    return v


def params_of(a):
    if a.json_file:
        return json.loads(Path(a.json_file).expanduser().read_text())
    return json.loads(a.json or "{}")


def model_of(a):
    return a.model.replace(BASE, "").strip("/")


def estimate(model, params):
    try:
        return request("POST", f"estimate/{model}", params)[0]
    except ApiError as e:
        if e.code in (404, 405):
            print("  (no estimate for this endpoint - cost unknown, check console.higgsfield.ai)", file=sys.stderr)
            return {}
        die(e)


def cost(est):
    if "credits" not in est and est.get("pricing_description"):
        return "token-priced, no fixed estimate: " + est["pricing_description"]
    return f"{est.get('credits', '?')} credits (~${est.get('usd', '?')})"


def ledger_rows():
    if not LEDGER.exists():
        return []
    with LEDGER.open(newline="") as f:
        return list(csv.DictReader(f))


def submitted(rid):
    return next((r for r in ledger_rows() if r["request_id"] == rid and r["event"] == "submitted"), {})


def log(event, model, name, est, params, files, rid, corr="", out=""):
    HOME.mkdir(parents=True, exist_ok=True)
    new = not LEDGER.exists()
    prompt = " ".join(str(params.get("prompt", "")).split())[:300]
    with LEDGER.open("a", newline="") as f:
        w = csv.writer(f)
        if new:
            w.writerow(LEDGER_COLS)
        w.writerow([datetime.now().strftime("%Y-%m-%d %H:%M:%S"), event, model, name,
                    est.get("credits", ""), est.get("usd", ""), prompt, " | ".join(map(str, files)),
                    rid, corr, str(out)])


def poll(rid, timeout):
    delay, t0, last = 2.0, time.time(), None
    while True:
        try:
            res = request("GET", f"requests/{rid}/status")[0]
            if res.get("status") != last:
                last = res.get("status")
                print(f"  {last}  ({int(time.time() - t0)}s)", file=sys.stderr)
            if last in TERMINAL:
                return res
        except ApiError as e:
            if e.code < 500:
                die(e)
        except (urllib.error.URLError, TimeoutError, ConnectionError, ValueError):
            pass  # transient - keep polling
        if time.time() - t0 > timeout:
            sys.exit(f"Still running after {timeout}s (it continues on Higgsfield). Later: hfapi collect {rid}")
        time.sleep(delay + random.uniform(0, 0.5))
        delay = min(delay * 1.5, 10.0)


def output_urls(res):
    urls = []

    def walk(o, key=""):
        if isinstance(o, dict):
            for k, x in o.items():
                if k not in ("status_url", "cancel_url"):
                    walk(x, k)
        elif isinstance(o, list):
            for x in o:
                walk(x, key)
        elif key == "url" and isinstance(o, str) and o.startswith("http") and o not in urls:
            urls.append(o)

    walk(res)
    return urls


def download(res, out, model, name):
    urls = output_urls(res)
    out.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    tag = model.replace("/", "-")
    files = []
    for i, u in enumerate(urls, 1):
        stem = "_".join(x for x in ("HFAPI", stamp, tag, name, str(i) if len(urls) > 1 else "") if x)
        try:
            r = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=600)
        except urllib.error.HTTPError as e:
            print(f"  could not download output {i} ({e.code}) - outputs expire after ~7 days: {u}")
            continue
        with r:
            ext = (Path(urllib.parse.urlparse(u).path).suffix
                   or mimetypes.guess_extension(r.headers.get_content_type()) or ".bin")
            dest = out / f"{stem}{ext}"
            with dest.open("wb") as f:
                shutil.copyfileobj(r, f)
        files.append(dest)
        print(f"  saved {dest}")
    return files


def finish(rid, model, name, est, params, out, timeout):
    res = poll(rid, timeout)
    status = res.get("status")
    files = download(res, out, model, name) if status == "completed" else []
    if status == "completed" and not files:
        print("  completed but no output URL found - raw response:\n" + json.dumps(res, indent=2))
    log(status, model, name, est, params, files, rid, out=out)
    if status != "completed":
        sys.exit(f"{status.upper()}: {res.get('error') or 'no output'} - not charged (refunded automatically)")
    print(f"DONE - {len(files)} file(s). Charged to the API account: {cost(est)}. MCP credits untouched.")


def today_out():
    return HOME / "outputs" / datetime.now().strftime("%Y-%m-%d")


def cmd_check(a):
    print(BANNER)
    try:
        est = request("POST", "estimate/higgsfield-ai/soul/v2/standard", {"prompt": "connection test"})[0]
    except ApiError as e:
        if e.code == 401:
            sys.exit(f"Key REJECTED ({e.detail}).\n{SETUP}")
        die(e)
    except urllib.error.URLError as e:
        sys.exit(f"Network error talking to {BASE}: {e.reason}")
    print(f"Key OK - api.higgsfield.ai accepted it. Sample price: 1 Soul 2 image = {cost(est)}. Nothing charged.")


def cmd_estimate(a):
    model = model_of(a)
    est = estimate(model, resolve(params_of(a)))
    print(f"{BANNER}\n{model}: {cost(est)} - estimate only, nothing charged")


def cmd_run(a):
    model, params = model_of(a), resolve(params_of(a))
    est = estimate(model, params)
    print(f"{BANNER}\nmodel : {model}\ncost  : {cost(est)} for this generation")
    if not a.yes:
        print("DRY RUN - nothing submitted, nothing charged. Same command + --yes to generate.")
        return
    name = re.sub(r"[^A-Za-z0-9._-]+", "-", a.name).strip("-")
    out = Path(a.out).expanduser() if a.out else today_out()
    sub, corr = api("POST", model, params)
    rid = sub["request_id"]
    log("submitted", model, name, est, params, [], rid, corr, out)
    print(f"submitted: {rid}")
    if a.no_wait:
        print(f"collect later: hfapi collect {rid}")
        return
    finish(rid, model, name, est, params, out, a.timeout)


def cmd_status(a):
    print(json.dumps(api("GET", f"requests/{a.request_id}/status")[0], indent=2, ensure_ascii=False))


def cmd_collect(a):
    done = [r for r in ledger_rows() if r["request_id"] == a.request_id and r["event"] == "completed"]
    if done:
        print(f"already collected: {done[-1]['files']}")
        return
    sub = submitted(a.request_id)
    out = Path(a.out).expanduser() if a.out else Path(sub.get("out_dir") or today_out())
    est = {"credits": sub.get("credits_est", ""), "usd": sub.get("usd_est", "")}
    finish(a.request_id, sub.get("model", "unknown-model"), sub.get("name", ""), est,
           {"prompt": sub.get("prompt", "")}, out, a.timeout)


def cmd_cancel(a):
    api("POST", f"requests/{a.request_id}/cancel")
    sub = submitted(a.request_id)
    log("canceled", sub.get("model", ""), sub.get("name", ""), {}, {"prompt": sub.get("prompt", "")}, [],
        a.request_id)
    print(f"canceled {a.request_id} - refunded")


def cmd_upload(a):
    print(upload(a.file))


def cmd_ledger(a):
    rows = ledger_rows()
    done = [r for r in rows if r["event"] == "completed"]
    month = datetime.now().strftime("%Y-%m")

    def spend(rs):
        return sum(float(r["usd_est"] or 0) for r in rs)

    print(f"{BANNER}\nledger: {LEDGER}")
    print(f"paid generations: {len(done)} | est. spend ${spend(done):.2f} total, "
          f"${spend([r for r in done if r['time'].startswith(month)]):.2f} this month")
    for r in rows[-a.n:]:
        usd = f"${r['usd_est'] or '?'}" if r["event"] in ("submitted", "completed") else "not charged"
        print(f"  {r['time']}  {r['event']:<9}  {r['model']:<46}  {usd:<11}  {r['name']}")


def main():
    ap = argparse.ArgumentParser(prog="hfapi", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("check")
    for name in ("estimate", "run"):
        p = sub.add_parser(name)
        p.add_argument("model", help="endpoint id, e.g. bytedance/seedance-2.0/reference-to-video")
        g = p.add_mutually_exclusive_group()
        g.add_argument("--json", help="model parameters as a JSON object")
        g.add_argument("--json-file", help="file holding the JSON parameters")
        if name == "run":
            p.add_argument("--yes", action="store_true", help="actually submit (PAID)")
            p.add_argument("--name", default="", help="short label for filenames and the ledger")
            p.add_argument("--out", help="output folder (default $HFAPI_HOME/outputs/<date>)")
            p.add_argument("--no-wait", action="store_true", help="submit and return; hfapi collect ID later")
            p.add_argument("--timeout", type=int, default=2400, help="seconds to wait (default 2400)")
    for name in ("status", "collect", "cancel"):
        p = sub.add_parser(name)
        p.add_argument("request_id")
        if name == "collect":
            p.add_argument("--out")
            p.add_argument("--timeout", type=int, default=2400)
    sub.add_parser("upload").add_argument("file")
    sub.add_parser("ledger").add_argument("-n", type=int, default=20)
    a = ap.parse_args()
    try:
        globals()[f"cmd_{a.cmd}"](a)
    except KeyboardInterrupt:
        sys.exit("\ninterrupted - a submitted request keeps running on Higgsfield; hfapi collect <request_id>")


if __name__ == "__main__":
    main()
