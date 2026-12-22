#!/usr/bin/env python3
"""Malice Pauses: scale every pause by one ratio, keep or lengthen the chosen holds.
  python3 malice_pauses.py IN OUT [--k 0.71] [--hold T=SEC ...] [--db -36]
IN = clean VO (wav/mp3) or a raw talking-head video. No music or SFX may be mixed in.
--hold T=SEC : the pause at time T (seconds in IN) becomes SEC long. On video a hold cannot exceed the natural pause.
Writes OUT and OUT.map.json ([old_time, new_time] points) to move captions, beats and cues."""
import argparse, json, os, subprocess, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pause_check import pauses

SR = 48000
ap = argparse.ArgumentParser(); ap.add_argument("inp"); ap.add_argument("out"); ap.add_argument("--k", type=float, default=0.71)
ap.add_argument("--hold", action="append", default=[]); ap.add_argument("--db", type=float, default=-36); a = ap.parse_args()
if os.path.abspath(a.inp) == os.path.abspath(a.out): sys.exit("OUT must be a new file")
probe = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=codec_name:stream_disposition=attached_pic", "-of", "csv=p=0", a.inp], capture_output=True, text=True).stdout.strip()
video = bool(probe) and not probe.endswith(",1")
P, total = pauses(a.inp, a.db)
holds = {}
for h in a.hold:
    t, s = map(float, h.split("="))
    i = min(range(len(P)), key=lambda i: max(P[i][0] - t, t - P[i][0] - P[i][1], 0))
    if max(P[i][0] - t, t - P[i][0] - P[i][1]) > 0.25: sys.exit(f"no pause near {t}s")
    holds[i] = s
segs, pos, shift, mp = [], 0.0, 0.0, [[0, 0]]      # segs: (start, end, extra seconds inserted after it)
for i, (s, d) in enumerate(P):
    want = holds.get(i, max(min(d, 0.12), d * a.k)); mid = s + d / 2
    if video and want > d: print(f"hold at {s:.2f}s stays at its natural {d:.2f}s (video)"); want = d
    if want < d - 0.02:
        c = (d - want) / 2; segs.append((pos, mid - c, 0)); pos = mid + c
    elif want > d + 0.02:
        segs.append((pos, mid, want - d)); pos = mid
    mp += [[round(s, 3), round(s + shift, 3)], [round(s + d, 3), round(s + d + shift + want - d if abs(want - d) > 0.02 else s + d + shift, 3)]]
    if abs(want - d) > 0.02: shift += want - d
segs.append((pos, total, 0)); mp.append([round(total, 3), round(total + shift, 3)])
if video:
    f = "".join(f"[0:v]trim={s:.4f}:{e:.4f},setpts=PTS-STARTPTS[v{i}];[0:a]atrim={s:.4f}:{e:.4f},asetpts=PTS-STARTPTS,afade=t=in:d=0.005,afade=t=out:st={max(e-s-.005,0):.4f}:d=0.005[a{i}];" for i, (s, e, _) in enumerate(segs))
    f += "".join(f"[v{i}][a{i}]" for i in range(len(segs))) + f"concat=n={len(segs)}:v=1:a=1[v][a]"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a.inp, "-filter_complex", f, "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-crf", "14", "-preset", "medium", "-c:a", "aac", "-b:a", "320k", a.out], check=True)
else:
    x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", a.inp, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32)
    n = int(.005 * SR); up = np.linspace(0, 1, n, dtype=np.float32); parts = []
    for i, (s, e, extra) in enumerate(segs):
        y = x[int(s * SR):int(e * SR)].copy()
        if i: y[:n] *= up
        if i < len(segs) - 1: y[-n:] *= up[::-1]
        parts.append(y)
        if extra:                                     # stretch the pause with its own quiet, mirrored, so the room sound matches
            q = x[int((e - .04) * SR):int((e + .04) * SR)]; loop = np.concatenate([q, q[::-1]])
            z = np.resize(loop, int(extra * SR)).copy(); z[:n] *= up; z[-n:] *= up[::-1]; parts.append(z)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", a.out], input=np.concatenate(parts).tobytes(), check=True)
json.dump(mp, open(a.out + ".map.json", "w"))
print(f"{total:.2f}s -> {total + shift:.2f}s, {len(P)} pauses, {len(holds)} holds, {'video' if video else 'audio'}")
