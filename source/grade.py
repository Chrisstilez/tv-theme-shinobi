#!/usr/bin/env python3
"""Grade downloaded wallpapers for the Clean Your TV launcher.

The app row occupies roughly the bottom fifth of the frame and renders app
logos as white marks, so every image gets a bottom scrim. Each is then pulled
toward its theme's temperature so the focus accent reads as part of the image
rather than stuck on top of it.
"""
import os, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
SRC  = os.path.join(HERE, "wh", "full")
SCALE = os.environ.get("RENDER_SCALE", "1")
OUT  = os.path.join(HERE, "graded" + ("4k" if SCALE == "2" else ""))
os.makedirs(OUT, exist_ok=True)
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

GRADES = {
 "naruto": dict(src="naruto.jpg", pos="center 20%", size="113%",
   # the ground is already pure black, so only the row band needs protecting;
   # a faint ember wash at the floor ties it to the amber focus colour
   layers=["linear-gradient(0deg,rgba(4,3,2,0.86) 0%,rgba(6,4,2,0.56) 11%,"
           "rgba(8,5,3,0.20) 22%,rgba(0,0,0,0) 36%)",
           "radial-gradient(ellipse 120% 54% at 50% 112%,rgba(255,138,28,0.10) 0%,"
           "rgba(0,0,0,0) 64%)"],
   filter="saturate(1.06) contrast(1.04) brightness(0.98)"),

 "sasuke": dict(src="sasuke.png", pos="center 46%",
   # cool the slate foreground so the pale-blue focus edge belongs here
   layers=["linear-gradient(0deg,rgba(3,4,8,0.95) 0%,rgba(4,5,10,0.82) 13%,"
           "rgba(5,6,12,0.44) 27%,rgba(0,0,0,0) 47%)",
           "linear-gradient(0deg,rgba(28,24,64,0.26) 0%,rgba(16,18,46,0.14) 55%,"
           "rgba(0,0,0,0) 100%)",
           "linear-gradient(180deg,rgba(3,4,9,0.80) 0%,rgba(4,5,11,0.52) 14%,"
           "rgba(0,0,0,0) 34%)",
           "radial-gradient(ellipse 58% 42% at 10% 8%,rgba(2,3,7,0.62) 0%,"
           "rgba(0,0,0,0) 70%)"],
   filter="saturate(0.82) contrast(1.08) brightness(0.78) hue-rotate(-10deg)"),

 "itachi": dict(src="itachi.png", pos="center 40%",
   # already the right palette; just deepen the floor and let the moon carry it
   layers=["linear-gradient(0deg,rgba(3,1,2,0.95) 0%,rgba(4,2,3,0.80) 12%,"
           "rgba(5,2,3,0.40) 26%,rgba(0,0,0,0) 44%)",
           "linear-gradient(180deg,rgba(3,1,2,0.40) 0%,rgba(0,0,0,0) 22%)"],
   filter="saturate(1.06) contrast(1.08) brightness(0.94)"),

 "kakashi": dict(src="kakashi.png", pos="center 26%", size="118%",
   # cyan line art on black: protect the lines, only scrim where the row sits
   layers=["linear-gradient(0deg,rgba(4,6,8,0.94) 0%,rgba(6,8,10,0.74) 12%,"
           "rgba(8,10,13,0.34) 25%,rgba(0,0,0,0) 42%)",
           "linear-gradient(180deg,rgba(5,7,9,0.42) 0%,rgba(0,0,0,0) 20%)"],
   filter="saturate(1.02) contrast(1.04) brightness(0.96)"),
}

TPL = """<!doctype html><html><head><meta charset="utf-8"><style>
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:1920px;height:1080px;overflow:hidden;background:#000}}
.s{{position:relative;width:1920px;height:1080px}}
.img{{position:absolute;inset:0;background:url('file://{src}') {pos}/{size} no-repeat;
  filter:{filter}}}
.ov{{position:absolute;inset:0}}
</style></head><body><div class="s">
<div class="img"></div>{overlays}
</div></body></html>"""

for slug, g in GRADES.items():
    src = os.path.join(SRC, g["src"])
    overlays = "".join(f'<div class="ov" style="background:{l}"></div>'
                       for l in g["layers"])
    html = TPL.format(src=src, pos=g["pos"], size=g.get("size", "cover"),
                      filter=g["filter"], overlays=overlays)
    hp = os.path.join(OUT, f"{slug}.html"); open(hp, "w").write(html)
    png = os.path.join(OUT, f"{slug}.png")
    if os.path.exists(png): os.remove(png)
    subprocess.run([CHROME, "--headless", "--disable-gpu", "--hide-scrollbars",
                    "--force-device-scale-factor=" + SCALE, "--window-size=1920,1080",
                    "--virtual-time-budget=5000",
                    f"--screenshot={png}", f"file://{hp}"],
                   capture_output=True, timeout=180)
    print(f"{slug:9}", "ok" if os.path.exists(png) else "FAIL")
