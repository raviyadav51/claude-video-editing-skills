#!/usr/bin/env python3
"""9:16 -> 1:1 by the Gaussian blur method: the whole video fitted in the middle, its own blurred copy filling the sides.

  blur_1x1.py VIDEO [VIDEO ...] [--to DIR] [--size 1080] [--sigma 40] [--dim 0.04]

Output: same folder (or --to DIR), "9x16" in the name becomes "1x1", else "_1x1" is added.
An existing file is never overwritten: the next free name gets _2, _3 ...
Frames, length and audio stay as they are (audio is copied, not re-encoded)."""
import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

FULL = Path("/opt/homebrew/opt/ffmpeg-full/bin")
FF = str(FULL / "ffmpeg") if (FULL / "ffmpeg").exists() else shutil.which("ffmpeg")
FP = str(FULL / "ffprobe") if (FULL / "ffprobe").exists() else shutil.which("ffprobe")
MP4_AUDIO = {"aac", "mp3", "ac3", "eac3", "alac"}


def probe(p):
    r = subprocess.run([FP, "-v", "error", "-count_packets", "-show_streams", "-of", "json", str(p)],
                       capture_output=True, text=True, check=True)
    st = json.loads(r.stdout)["streams"]
    v = next(s for s in st if s["codec_type"] == "video" and not s.get("disposition", {}).get("attached_pic"))
    w, h = int(v["width"]), int(v["height"])
    rot = next((abs(int(d["rotation"])) for d in v.get("side_data_list", []) if "rotation" in d), 0)
    if rot % 180 == 90:                              # phone footage stored sideways; ffmpeg turns it upright
        w, h = h, w
    return dict(v=v, a=next((s for s in st if s["codec_type"] == "audio"), None), w=w, h=h, n=int(v["nb_read_packets"]))


def out_path(src, to):
    stem = re.sub(r"9\s*[x×:_-]\s*16", "1x1", src.stem, flags=re.I)
    if stem == src.stem:
        stem += "_1x1"
    d = to or src.parent
    o, k = d / f"{stem}.mp4", 2
    while o.exists():
        o = d / f"{stem}_{k}.mp4"; k += 1
    return o


def convert(src, o, size, sigma, dim):
    i = probe(src)
    if i["w"] >= i["h"]:
        raise SystemExit(f"{src.name}: {i['w']}x{i['h']} is not vertical, nothing to do")
    if i["v"].get("color_transfer") in ("smpte2084", "arib-std-b67"):
        raise SystemExit(f"{src.name}: HDR source, convert it to SDR first or the colours will shift")
    fc = (f"[0:v]split[b][f];[b]scale={size}:{size}:force_original_aspect_ratio=increase,crop={size}:{size},"
          f"gblur=sigma={sigma * size / 1080:g},eq=brightness=-{dim}[bg];[f]scale=-2:{size}:flags=lanczos[fg];"
          f"[bg][fg]overlay=(W-w)/2:0,setsar=1,format=yuv420p[v]")
    tags = []
    for k, opt in (("color_range", "-color_range"), ("color_space", "-colorspace"), ("color_primaries", "-color_primaries"),
                   ("color_transfer", "-color_trc")):
        if i["v"].get(k) not in (None, "unknown", "reserved"):
            tags += [opt, i["v"][k]]
    aud = [] if not i["a"] else ["-map", "0:a:0", "-c:a", "copy"] if i["a"]["codec_name"] in MP4_AUDIO else \
        ["-map", "0:a:0", "-c:a", "aac", "-b:a", "256k"]
    subprocess.run([FF, "-v", "error", "-n", "-i", str(src), "-filter_complex", fc, "-map", "[v]", *aud, "-c:v", "libx264",
                    "-crf", "16", "-preset", "medium", *tags, "-fps_mode", "passthrough", "-movflags", "+faststart", str(o)], check=True)
    r = probe(o)
    ok = (r["w"], r["h"]) == (size, size) and r["n"] == i["n"] and bool(r["a"]) == bool(i["a"])
    print(f"{'OK ' if ok else 'CHECK '} {o}  {r['w']}x{r['h']}  frames {r['n']}/{i['n']}  audio {'yes' if r['a'] else 'none'}")
    return ok


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("videos", nargs="+", type=Path)
    a.add_argument("--to", type=Path)
    a.add_argument("--size", type=int, default=1080)
    a.add_argument("--sigma", type=float, default=40)
    a.add_argument("--dim", type=float, default=0.04)
    a = a.parse_args()
    if a.to and not a.to.is_dir():
        raise SystemExit(f"no such folder: {a.to}")
    ok = [convert(s, out_path(s, a.to), a.size, a.sigma, a.dim) for s in a.videos]     # one at a time, on purpose
    sys.exit(0 if all(ok) else 1)


if __name__ == "__main__":
    main()
