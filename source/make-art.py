#!/usr/bin/env python3
"""Render four dark atmospheric wallpapers (1920x1080) for the Shinobi theme family."""
import os, subprocess, sys

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "art")
os.makedirs(OUT, exist_ok=True)

GRAIN = ("url(\"data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' "
         "width='300' height='300'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' "
         "baseFrequency='0.75' numOctaves='3' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect "
         "width='300' height='300' filter='url(%23n)'/%3E%3C/svg%3E\")")

SHELL = """<!doctype html><html><head><meta charset="utf-8"><style>
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:1920px;height:1080px;overflow:hidden;background:{base}}}
.stage{{position:relative;width:1920px;height:1080px;background:{base};isolation:isolate}}
.lyr{{position:absolute;inset:0}}
.grain{{position:absolute;inset:-50px;background-image:{grain};background-repeat:repeat;
  opacity:{grain_op};mix-blend-mode:overlay;pointer-events:none}}
.vig{{position:absolute;inset:0;background:
  radial-gradient(ellipse 78% 74% at 50% 48%, rgba(0,0,0,0) 42%, rgba(0,0,0,{vig}) 100%)}}
svg{{position:absolute;inset:0;width:1920px;height:1080px;overflow:visible}}
</style></head><body><div class="stage">
{layers}
<div class="grain"></div><div class="vig"></div>
</div></body></html>"""


def layer(css):
    return f'<div class="lyr" style="{css}"></div>'


# ---------------------------------------------------------------- Naruto
naruto = dict(
    base="#0b0907", grain_op="0.055", vig="0.62",
    layers="".join([
        # low ember field, lit from below-left
        layer("background:radial-gradient(ellipse 128% 86% at 20% 114%,"
              "rgba(255,150,34,0.50) 0%,rgba(222,80,24,0.25) 32%,"
              "rgba(120,36,12,0.09) 56%,rgba(0,0,0,0) 74%)"),
        # second hotter core, tighter
        layer("background:radial-gradient(ellipse 54% 36% at 14% 116%,"
              "rgba(255,196,96,0.34) 0%,rgba(255,138,28,0.14) 44%,rgba(0,0,0,0) 72%)"),
        # cool counter-light, keeps it from going flat orange
        layer("background:radial-gradient(ellipse 80% 60% at 90% 4%,"
              "rgba(96,112,140,0.10) 0%,rgba(0,0,0,0) 64%)"),
    ]))

# ---------------------------------------------------------------- Sasuke
# a thin, real branching arc - drawn, not a cartoon bolt
BOLT = """
<svg viewBox="0 0 1920 1080" xmlns="http://www.w3.org/2000/svg">
 <defs>
  <filter id="wide" x="-60%" y="-30%" width="220%" height="160%">
    <feGaussianBlur stdDeviation="26"/>
  </filter>
  <filter id="mid" x="-60%" y="-30%" width="220%" height="160%">
    <feGaussianBlur stdDeviation="7"/>
  </filter>
  <linearGradient id="fade" x1="0.62" y1="0" x2="0.18" y2="1">
    <stop offset="0"    stop-color="#a8dbff" stop-opacity="0"/>
    <stop offset="0.16" stop-color="#a8dbff" stop-opacity="0.85"/>
    <stop offset="0.62" stop-color="#cfe9ff" stop-opacity="0.55"/>
    <stop offset="1"    stop-color="#a8dbff" stop-opacity="0"/>
  </linearGradient>
 </defs>
 <g fill="none" stroke-linecap="round" stroke-linejoin="round">
  <g filter="url(#wide)" opacity="0.26" stroke="#7fc4f5" stroke-width="16">
    <path d="M1612 -40 L1548 206 L1611 250 L1472 540 L1528 586 L1386 918 L1430 1120"/>
  </g>
  <g filter="url(#mid)" opacity="0.30" stroke="url(#fade)" stroke-width="4">
    <path d="M1612 -40 L1548 206 L1611 250 L1472 540 L1528 586 L1386 918 L1430 1120"/>
    <path d="M1548 206 L1402 300 L1436 338"/>
    <path d="M1472 540 L1668 602"/>
    <path d="M1386 918 L1240 968"/>
  </g>
  <g opacity="0.34" stroke="url(#fade)" stroke-width="1.1">
    <path d="M1612 -40 L1548 206 L1611 250 L1472 540 L1528 586 L1386 918 L1430 1120"/>
  </g>
 </g>
</svg>"""

sasuke = dict(
    base="#06070b", grain_op="0.05", vig="0.60",
    layers="".join([
        layer("background:radial-gradient(ellipse 104% 70% at 62% -10%,"
              "rgba(118,88,184,0.44) 0%,rgba(64,50,112,0.20) 36%,rgba(28,22,54,0.08) 56%,rgba(0,0,0,0) 78%)"),
        layer("background:radial-gradient(ellipse 60% 48% at 82% 24%,"
              "rgba(120,190,245,0.095) 0%,rgba(0,0,0,0) 64%)"),
        layer("background:linear-gradient(0deg,rgba(4,5,9,0.72) 0%,rgba(0,0,0,0) 42%)"),
        BOLT,
    ]))

# ---------------------------------------------------------------- Itachi
itachi = dict(
    base="#040203", grain_op="0.045", vig="0.50",
    layers="".join([
        # vast crimson haze bleeding in from above
        layer("background:radial-gradient(ellipse 190% 210% at 50% -78%,"
              "rgba(208,26,56,0.60) 0%,rgba(178,22,48,0.36) 16%,"
              "rgba(140,16,38,0.22) 30%,rgba(96,11,26,0.13) 46%,"
              "rgba(54,6,15,0.065) 64%,rgba(20,2,6,0.022) 82%,"
              "rgba(0,0,0,0) 100%)"),
        # off-centre bloom so the field is not mirror-symmetrical
        layer("background:radial-gradient(ellipse 72% 58% at 31% 4%,"
              "rgba(214,30,62,0.17) 0%,rgba(0,0,0,0) 68%)"),
        # faint answering warmth at the floor
        layer("background:radial-gradient(ellipse 96% 34% at 50% 118%,"
              "rgba(186,22,48,0.13) 0%,rgba(0,0,0,0) 74%)"),
        # ash veil across the middle
        layer("background:linear-gradient(0deg,rgba(0,0,0,0) 22%,"
              "rgba(150,140,138,0.035) 50%,rgba(0,0,0,0) 76%)"),
    ]))

# ---------------------------------------------------------------- Kakashi
CUT = """
<svg viewBox="0 0 1920 1080" xmlns="http://www.w3.org/2000/svg">
 <defs>
  <linearGradient id="cut" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0"    stop-color="#5fe3f0" stop-opacity="0"/>
    <stop offset="0.18" stop-color="#5fe3f0" stop-opacity="0.42"/>
    <stop offset="0.54" stop-color="#d8fbff" stop-opacity="0.80"/>
    <stop offset="0.72" stop-color="#9beef7" stop-opacity="0.46"/>
    <stop offset="0.90" stop-color="#5fe3f0" stop-opacity="0.12"/>
    <stop offset="1"    stop-color="#5fe3f0" stop-opacity="0"/>
  </linearGradient>
  <filter id="cutglow" x="-10%" y="-900%" width="120%" height="1900%">
    <feGaussianBlur stdDeviation="10"/>
  </filter>
 </defs>
 <rect x="150" y="576" width="1620" height="4" fill="url(#cut)"
       filter="url(#cutglow)" opacity="0.55"/>
 <rect x="150" y="577.5" width="1620" height="1.1" fill="url(#cut)"/>
</svg>"""

kakashi = dict(
    base="#0a0c0e", grain_op="0.058", vig="0.66",
    layers="".join([
        layer("background:linear-gradient(0deg,rgba(0,0,0,0) 14%,"
              "rgba(138,152,166,0.13) 40%,rgba(158,172,186,0.17) 53%,"
              "rgba(138,152,166,0.07) 66%,rgba(0,0,0,0) 86%)"),
        layer("background:radial-gradient(ellipse 88% 52% at 34% 56%,"
              "rgba(176,192,206,0.075) 0%,rgba(0,0,0,0) 68%)"),
        layer("background:linear-gradient(0deg,rgba(6,8,10,0.80) 0%,rgba(0,0,0,0) 34%)"),
        layer("background:radial-gradient(ellipse 70% 40% at 60% 54%,"
              "rgba(95,227,240,0.055) 0%,rgba(0,0,0,0) 62%)"),
        CUT,
    ]))

THEMES = dict(naruto=naruto, sasuke=sasuke, itachi=itachi, kakashi=kakashi)

CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

for name, cfg in THEMES.items():
    html = SHELL.format(grain=GRAIN, **cfg)
    hp = os.path.join(OUT, f"{name}.html")
    with open(hp, "w") as f:
        f.write(html)
    png = os.path.join(OUT, f"{name}.png")
    if os.path.exists(png):
        os.remove(png)
    r = subprocess.run([
        CHROME, "--headless", "--disable-gpu", "--hide-scrollbars",
        "--force-device-scale-factor=1", "--window-size=1920,1080",
        "--default-background-color=00000000",
        f"--screenshot={png}", f"file://{hp}",
    ], capture_output=True, text=True, timeout=120)
    ok = os.path.exists(png)
    print(f"{name:9} render={'ok' if ok else 'FAIL'}", end="")
    if not ok:
        print("\n" + r.stderr[-600:])
        sys.exit(1)
    print(f"  {os.path.getsize(png)/1024:.0f} KiB png")
