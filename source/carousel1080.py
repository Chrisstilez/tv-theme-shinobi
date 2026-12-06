#!/usr/bin/env python3
"""Re-encode the carousels at 1080p so each package downloads well inside the
launcher's 60-second total budget.

11.5 MB needed ~1.6 Mbps sustained for the whole 60s window. ~3.6 MB needs
about 480 kbps, roughly a seven-fold margin. The dissolve is also shortened
from 1.5s to 1.2s, which is where almost all the bitrate goes.
"""
import json, os, subprocess, sys, glob

HERE = os.path.dirname(os.path.abspath(__file__))
GRD  = os.path.join(HERE, "cargraded")
OUT  = os.path.join(HERE, "video"); os.makedirs(OUT, exist_ok=True)
W, H, FPS = 1920, 1080, 30
D, T = 6.0, 1.2
CAP = 4194304                 # videoFhdBytes
TARGET = 0.86                 # leave headroom under the cap

report = {}
for theme in ("naruto", "sasuke", "itachi", "kakashi"):
    frames = sorted(glob.glob(os.path.join(GRD, f"{theme}-*.png")))
    if not frames:
        print(f"no graded frames for {theme}"); sys.exit(1)
    seq = frames + [frames[0]]
    N = len(seq)
    total = (N - 1) * (D - T) + T

    args = []
    for f in seq:
        args += ["-loop", "1", "-framerate", str(FPS), "-t", str(D), "-i", f]
    parts, prev = [], "0:v"
    for k in range(1, N):
        lbl = f"x{k}"
        parts.append(f"[{prev}][{k}:v]xfade=transition=fade:duration={T}"
                     f":offset={k*(D-T)}[{lbl}]")
        prev = lbl
    fc = ";".join(parts) + f";[{prev}]scale={W}:{H}:flags=lanczos,format=yuv420p[v]"

    br = int(CAP * TARGET * 8 / total)
    outp = os.path.join(OUT, f"{theme}-carousel-1080p.mp4")
    log  = os.path.join(OUT, f"{theme}-c1-pass")
    common = args + ["-filter_complex", fc, "-map", "[v]", "-t", str(total),
             "-c:v", "libx264", "-preset", "slow", "-b:v", str(br),
             "-maxrate", str(int(br * 1.4)), "-bufsize", str(br * 2),
             "-pix_fmt", "yuv420p", "-color_primaries", "bt709",
             "-color_trc", "bt709", "-colorspace", "bt709",
             "-color_range", "tv", "-movflags", "+faststart", "-an",
             "-r", str(FPS)]
    for p in (1, 2):
        cmd = ["ffmpeg", "-y", "-loglevel", "error"] + common + \
              ["-pass", str(p), "-passlogfile", log]
        cmd += ["-f", "mp4", os.devnull] if p == 1 else [outp]
        r = subprocess.run(cmd, capture_output=True, text=True)
        if r.returncode:
            print(f"{theme} pass{p} FAILED\n{r.stderr[-1500:]}"); sys.exit(1)
    size = os.path.getsize(outp)
    # what the TV must sustain to finish the whole package inside 60s
    report[theme] = dict(images=len(frames), seconds=round(total, 1), size=size)
    print(f"{theme:9} {len(frames)} imgs {total:5.1f}s {size:>9,}B "
          f"({100*size/CAP:4.1f}% of 4 MiB)  needs "
          f"{size*8/60/1000:.0f} kbps over the 60s budget  "
          f"{'OK' if size <= CAP else 'OVER'}")

for f in glob.glob(os.path.join(OUT, "*-c1-pass*")):
    os.remove(f)
json.dump(report, open(os.path.join(OUT, "carousel1080.json"), "w"), indent=1)
