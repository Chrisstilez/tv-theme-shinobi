#!/usr/bin/env python3
"""Grade every carousel frame, then crossfade them into one seamless loop.

Each image is held still and dissolves into the next; no pan, no zoom.
The chain is img1 -> img2 -> ... -> imgN -> img1 again, and the output is
cut at the exact moment that last dissolve completes, so the loop restarts
on a clean img1 and every image gets the same time on screen.
"""
import json, os, subprocess, sys, glob

HERE = os.path.dirname(os.path.abspath(__file__))
SRC  = os.path.join(HERE, "wh", "carfull")
GRD  = os.path.join(HERE, "cargraded"); os.makedirs(GRD, exist_ok=True)
OUT  = os.path.join(HERE, "video"); os.makedirs(OUT, exist_ok=True)
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
W, H, FPS = 3840, 2160, 30
D, T = 7.0, 1.5                      # seconds on screen, seconds of dissolve
BUDGET = 12582912

# Same per-theme treatment as the stills: protect the band the app row sits
# in, then pull the image toward that theme's accent temperature.
GRADES = {
 "naruto": dict(
   layers=["linear-gradient(0deg,rgba(4,3,2,0.90) 0%,rgba(6,4,2,0.62) 11%,"
           "rgba(8,5,3,0.24) 23%,rgba(0,0,0,0) 38%)",
           "radial-gradient(ellipse 120% 54% at 50% 112%,rgba(255,138,28,0.10) 0%,"
           "rgba(0,0,0,0) 64%)",
           "linear-gradient(180deg,rgba(4,3,2,0.34) 0%,rgba(0,0,0,0) 20%)"],
   filter="saturate(1.04) contrast(1.04) brightness(0.90)"),
 "sasuke": dict(
   layers=["linear-gradient(0deg,rgba(3,4,8,0.93) 0%,rgba(4,5,10,0.76) 13%,"
           "rgba(5,6,12,0.34) 26%,rgba(0,0,0,0) 44%)",
           "linear-gradient(0deg,rgba(28,24,64,0.22) 0%,rgba(16,18,46,0.12) 55%,"
           "rgba(0,0,0,0) 100%)",
           "linear-gradient(180deg,rgba(3,4,9,0.62) 0%,rgba(0,0,0,0) 26%)"],
   filter="saturate(0.86) contrast(1.06) brightness(0.80) hue-rotate(-8deg)"),
 "itachi": dict(
   layers=["linear-gradient(0deg,rgba(3,1,2,0.94) 0%,rgba(4,2,3,0.78) 12%,"
           "rgba(5,2,3,0.36) 25%,rgba(0,0,0,0) 42%)",
           "linear-gradient(180deg,rgba(3,1,2,0.40) 0%,rgba(0,0,0,0) 20%)"],
   filter="saturate(1.06) contrast(1.07) brightness(0.90)"),
 "kakashi": dict(
   layers=["linear-gradient(0deg,rgba(4,6,8,0.93) 0%,rgba(6,8,10,0.72) 12%,"
           "rgba(8,10,13,0.30) 24%,rgba(0,0,0,0) 40%)",
           "linear-gradient(180deg,rgba(5,7,9,0.44) 0%,rgba(0,0,0,0) 20%)"],
   filter="saturate(1.00) contrast(1.04) brightness(0.90)"),
}

TPL = """<!doctype html><html><head><meta charset="utf-8"><style>
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:1920px;height:1080px;overflow:hidden;background:#000}}
.s{{position:relative;width:1920px;height:1080px}}
.img{{position:absolute;inset:0;background:url('file://{src}') center/cover no-repeat;
  filter:{filter}}}
.ov{{position:absolute;inset:0}}
</style></head><body><div class="s"><div class="img"></div>{ov}</div></body></html>"""


def grade(theme, src, dst):
    if os.path.exists(dst):
        return
    g = GRADES[theme]
    ov = "".join(f'<div class="ov" style="background:{l}"></div>' for l in g["layers"])
    hp = dst.replace(".png", ".html")
    open(hp, "w").write(TPL.format(src=src, filter=g["filter"], ov=ov))
    subprocess.run([CHROME, "--headless", "--disable-gpu", "--hide-scrollbars",
                    "--force-device-scale-factor=2", "--window-size=1920,1080",
                    "--virtual-time-budget=6000",
                    f"--screenshot={dst}", f"file://{hp}"],
                   capture_output=True, timeout=240)


def main():
    sets = json.load(open(os.path.join(HERE, "wh", "car", "sets.json")))["sets"]
    report = {}
    for theme, ids in sets.items():
        frames = []
        for n, i in enumerate(ids, 1):
            m = glob.glob(os.path.join(SRC, f"{theme}-{n:02d}-{i}.*"))
            if not m:
                print(f"missing source {theme} {i}"); sys.exit(1)
            dst = os.path.join(GRD, f"{theme}-{n:02d}.png")
            grade(theme, m[0], dst)
            if not os.path.exists(dst):
                print(f"grade FAILED {theme} {i}"); sys.exit(1)
            frames.append(dst)
        print(f"{theme}: graded {len(frames)} frames")

        seq = frames + [frames[0]]          # dissolve back into the first
        N = len(seq)
        total = (N - 1) * (D - T) + T       # cut exactly as the last dissolve ends

        args = []
        for f in seq:
            args += ["-loop", "1", "-framerate", str(FPS), "-t", str(D), "-i", f]
        parts, prev = [], "0:v"
        for k in range(1, N):
            lbl = f"x{k}"
            parts.append(f"[{prev}][{k}:v]xfade=transition=fade:duration={T}"
                         f":offset={k*(D-T)}[{lbl}]")
            prev = lbl
        fc = ";".join(parts) + f";[{prev}]format=yuv420p[v]"

        br = int(BUDGET * 0.90 * 8 / total)
        outp = os.path.join(OUT, f"{theme}-carousel-4k.mp4")
        log = os.path.join(OUT, f"{theme}-car-pass")
        common = args + ["-filter_complex", fc, "-map", "[v]", "-t", str(total),
                 "-c:v", "libx264", "-preset", "medium", "-b:v", str(br),
                 "-maxrate", str(int(br * 1.3)), "-bufsize", str(br * 2),
                 "-pix_fmt", "yuv420p", "-color_primaries", "bt709",
                 "-color_trc", "bt709", "-colorspace", "bt709",
                 "-color_range", "tv", "-movflags", "+faststart", "-an",
                 "-r", str(FPS), "-s", f"{W}x{H}"]
        for p in (1, 2):
            cmd = ["ffmpeg", "-y", "-loglevel", "error"] + common + \
                  ["-pass", str(p), "-passlogfile", log]
            cmd += ["-f", "mp4", os.devnull] if p == 1 else [outp]
            r = subprocess.run(cmd, capture_output=True, text=True)
            if r.returncode:
                print(f"{theme} pass{p} FAILED\n{r.stderr[-1800:]}"); sys.exit(1)
        size = os.path.getsize(outp)
        report[theme] = dict(images=len(frames), seconds=round(total, 1),
                             size=size, pct=round(100 * size / BUDGET, 1))
        print(f"  -> {len(frames)} images, {total:.1f}s, {size:,}B "
              f"({100*size/BUDGET:.1f}% of 12 MiB) "
              f"{'OK' if size <= BUDGET else 'OVER'}")
    for f in glob.glob(os.path.join(OUT, "*-car-pass*")):
        os.remove(f)
    json.dump(report, open(os.path.join(OUT, "carousel.json"), "w"), indent=1)

main()
