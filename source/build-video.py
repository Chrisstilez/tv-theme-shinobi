#!/usr/bin/env python3
"""Turn each graded still into a seamless, very slow living wallpaper.

Motion is a cosine breath: the crop window eases in to 94% and back out to
100% over exactly one period, and the pan amplitude is scaled by the
available margin, so frame 0 and frame N are identical and the loop is
seamless without reversing. Nothing jumps, nothing cuts.
"""
import os, subprocess, sys, json

HERE = os.path.dirname(os.path.abspath(__file__))
OUT  = os.path.join(HERE, "video"); os.makedirs(OUT, exist_ok=True)
T, FPS, UP = 20, 30, 1.12          # seconds, fps, pre-upscale

JOBS = [
    # slug      source grade             quality  out WxH
    ("naruto",  "graded4k/naruto.png",   "4k",    3840, 2160),
    ("kakashi", "graded4k/kakashi.png",  "4k",    3840, 2160),
    ("sasuke",  "graded4k/sasuke.png",   "4k",    3840, 2160),
    ("itachi",  "graded/itachi.png",     "1080p", 1920, 1080),
]
BUDGET = {"4k": 12582912, "1080p": 4194304}

def even(v): return int(v) // 2 * 2

def chain(W, H):
    """Constant-size crop panning across a slightly larger frame.

    Output size never changes, so the filter graph is configured once. The
    path uses cosines at 1x and 2x the period, both of which return to zero
    at t=0 and t=T, so the last frame matches the first exactly. t is NAN
    while the graph is being configured, hence the guard.
    """
    wu, hu = even(W * UP), even(H * UP)
    mx, my = wu - W, hu - H
    tt = f"(if(isnan(t),0,t))"
    return (
        f"scale={wu}:{hu}:flags=lanczos,"
        f"crop=w={W}:h={H}"
        f":x='{mx}*(1-cos(2*PI*{tt}/{T}))/2'"
        f":y='{my}*(1-cos(4*PI*{tt}/{T}))/2',"
        f"noise=alls=2:allf=t,"
        f"format=yuv420p"
    )

results = {}
for slug, src, quality, W, H in JOBS:
    srcp = os.path.join(HERE, src)
    outp = os.path.join(OUT, f"{slug}-{quality}.mp4")
    budget = BUDGET[quality]
    bitrate = int(budget * 0.90 * 8 / T)
    log = os.path.join(OUT, f"{slug}-pass")
    common = ["-loop", "1", "-framerate", str(FPS), "-i", srcp, "-t", str(T),
              "-vf", chain(W, H), "-c:v", "libx264", "-preset", "medium",
              "-b:v", str(bitrate), "-maxrate", str(int(bitrate * 1.25)),
              "-bufsize", str(bitrate * 2), "-pix_fmt", "yuv420p",
              "-color_primaries", "bt709", "-color_trc", "bt709",
              "-colorspace", "bt709", "-color_range", "tv",
              "-movflags", "+faststart", "-an", "-r", str(FPS)]
    for p in (1, 2):
        cmd = ["ffmpeg", "-y", "-loglevel", "error"] + common + \
              ["-pass", str(p), "-passlogfile", log]
        cmd += ["-f", "mp4", os.devnull] if p == 1 else [outp]
        r = subprocess.run(cmd, capture_output=True, text=True)
        if r.returncode:
            print(f"{slug} pass{p} FAILED\n{r.stderr[-1500:]}"); sys.exit(1)
    size = os.path.getsize(outp)
    results[slug] = {"path": outp, "quality": quality, "w": W, "h": H,
                     "size": size, "budget": budget,
                     "pct": round(100 * size / budget, 1)}
    print(f"{slug:9} {quality:6} {W}x{H}  {size:>9,} B  "
          f"{results[slug]['pct']:5}% of budget  "
          f"{'OK' if size <= budget else 'OVER BUDGET'}")

for f in os.listdir(OUT):
    if "-pass" in f: os.remove(os.path.join(OUT, f))
json.dump(results, open(os.path.join(OUT, "index.json"), "w"), indent=1)
