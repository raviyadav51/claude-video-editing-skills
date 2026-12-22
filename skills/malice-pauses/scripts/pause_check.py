#!/usr/bin/env python3
"""Pause contrast check for a clean VO (no music/SFX): python3 pause_check.py VO.wav [VO2.wav ...]
Lists every pause >= 0.12 s and says how alike they are. Leading and trailing silence is ignored."""
import re, statistics as st, subprocess, sys

def pauses(f, db=-36, dmin=0.12):
    e = subprocess.run(["ffmpeg", "-hide_banner", "-i", f, "-vn", "-af", f"silencedetect=noise={db}dB:d={dmin}", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    m = re.search(r"Duration: (\d+):(\d+):([\d.]+)", e)
    if not m: sys.exit(f"cannot read {f}")
    total = int(m[1]) * 3600 + int(m[2]) * 60 + float(m[3])
    p = [(float(a), float(d)) for a, d in re.findall(r"silence_start: (-?[\d.]+)[\s\S]*?silence_duration: ([\d.]+)", e)]
    return [(a, d) for a, d in p if a > 0.05 and a + d < total - 0.05], total

if __name__ == "__main__":
    for f in sys.argv[1:]:
        p, total = pauses(f)
        if len(p) < 4: print(f"{f}: only {len(p)} pauses, nothing to judge"); continue
        d = [x for _, x in p]; med = st.median(d)
        same = sum(0.65 * med <= x <= 1.35 * med for x in d) / len(d)
        holds = [(round(a, 2), round(x, 2)) for a, x in p if x >= 2 * med]
        print(f"{f}\n  {total:.1f}s, {len(d)} pauses, median {med:.2f}s, longest {max(d):.2f}s\n  within 35% of the median: {same:.0%}"
              f"\n  holds (2x median or more): {len(holds)} {holds[:12]}")
