#!/usr/bin/env python3
"""Build the Shinobi theme family for Clean Your TV (LG webOS).

Four co-installable dark themes. Shared layout language, four temperaments.
Every value encoding is taken from the published Theme API v1 contract and
from themes already accepted by the TV.
"""
import hashlib, json, os, re, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ART  = os.path.join(HERE, "final")
REPO = os.path.join(HERE, "repo")
OWNER, REPONAME = "Chrisstilez", "tv-theme-shinobi"
VERSION = "4.0.0"

# ---------------------------------------------------------------- encoders
def rgba(r, g, b, a=1.0):   return {"type": "color", "rgba": [r, g, b, a]}
def hexc(h, a=1.0):
    h = h.lstrip("#")
    return rgba(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)
def px(v):                  return {"type": "length", "unit": "px", "value": v}
def kw(v):                  return {"type": "keyword", "value": str(v)}
def scale(v):               return {"type": "scale", "amount": v}
def shadow(items):          return {"type": "shadow", "items": [
                                {"x": x, "y": y, "blur": b, "spread": s, "color": c}
                                for (x, y, b, s, c) in items]}
def none_shadow():          return shadow([(0, 0, 0, 0, rgba(0, 0, 0, 0))])
def grad(angle, stops):     return {"type": "gradient", "angle": angle,
                                "stops": [{"color": c, "position": p} for (c, p) in stops]}
def trans(prop, ms, ease):  return {"type": "transition", "property": prop,
                                "duration": ms, "easing": ease}
def filt(fns):              return {"type": "filter", "functions": [
                                {"name": n, "amount": a} for (n, a) in fns]}

def sel(*tokens):
    """sel(("card", ("focused",)), ("icon", ())) -> selector list"""
    out = []
    for t in tokens:
        part, states = (t, ()) if isinstance(t, str) else t
        out.append({"part": part, "states": list(states)})
    return out

def rule(selector, decls):
    return {"selector": selector, "declarations":
            [{"property": p, "value": v} for (p, v) in decls]}

def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()

# ---------------------------------------------------------------- shared skeleton
def icon_rules(bright, contrast):
    """Unify every app logo to a monochrome mark. Four brightness buckets,
    exactly as the engine classifies source artwork."""
    return [
        rule(sel(("icon", ("dark",))), [
            ("filter", filt([("grayscale", 1), ("brightness", bright), ("contrast", contrast)])),
            ("mix-blend-mode", kw("screen"))]),
        rule(sel(("icon", ("mid",))), [
            ("filter", filt([("grayscale", 1), ("contrast", min(10, contrast + 3))])),
            ("mix-blend-mode", kw("screen"))]),
        rule(sel(("icon", ("bright",))), [
            ("filter", filt([("grayscale", 1), ("invert", 1), ("brightness", 0.8),
                             ("contrast", 10)])),
            ("mix-blend-mode", kw("screen"))]),
        rule(sel(("icon", ("light",))), [
            ("filter", filt([("grayscale", 1), ("invert", 1), ("brightness", 1.3)])),
            ("mix-blend-mode", kw("screen"))]),
        rule(sel(("icon", ("glyph",))), [
            ("filter", filt([("brightness", 0), ("invert", 1)])),
            ("mix-blend-mode", kw("normal"))]),
    ]


def build_rules(t):
    """t is a theme spec dict. Returns the full rule list."""
    ink, dim_ink, faint = t["ink"], t["dim_ink"], t["faint"]
    acc = t["accent"]
    R = []

    # ---- ground -------------------------------------------------------
    R.append(rule(sel("home"), [
        ("background-color", hexc(t["ground"])),
        ("color", hexc(ink))]))

    # scrim: keeps the app row legible over the wallpaper without flattening it
    R.append(rule(sel("ambient"), [
        ("background-image", grad(0, [
            (hexc(t["scrim"], t["scrim_a"]), 0),
            (hexc(t["scrim"], t["scrim_a"] * 0.42), 30),
            (rgba(0, 0, 0, 0), 62),
            (hexc(t["scrim"], t["scrim_a"] * 0.30), 100)]))]))

    # the launcher's big hero word is removed in every variant: the wallpaper is the hero
    R.append(rule(sel("hero"), [
        ("color", rgba(0, 0, 0, 0)),
        ("text-shadow", none_shadow())]))
    R.append(rule(sel("greeting"), [
        ("color", rgba(0, 0, 0, 0)),
        ("text-shadow", none_shadow())]))

    # ---- clock cluster -------------------------------------------------
    R.append(rule(sel("clock"), [
        ("color", hexc(ink)),
        ("font-weight", kw(t["clock_w"])),
        ("font-size", px(t["clock_px"])),
        ("letter-spacing", px(t["clock_ls"])),
        ("text-shadow", shadow([(0, 2, 18, 0, hexc(t["scrim"], 0.62))]))]))
    R.append(rule(sel("period"), [
        ("color", hexc(dim_ink)),
        ("font-weight", kw("400")),
        ("letter-spacing", px(2))]))
    R.append(rule(sel("date"), [
        ("color", hexc(dim_ink)),
        ("font-size", px(t["date_px"])),
        ("letter-spacing", px(t["date_ls"])),
        ("text-transform", kw(t["date_tt"])),
        ("font-weight", kw("400"))]))
    R.append(rule(sel("divider"), [("background-color", hexc(faint, 0.28))]))

    # ---- header controls ------------------------------------------------
    for part in ("shortcut", "input-icon", "network-icon", "settings-icon"):
        R.append(rule(sel(part), [
            ("color", hexc(dim_ink)),
            ("background-color", rgba(0, 0, 0, 0)),
            ("border-color", hexc(faint, 0.18)),
            ("border-width", px(1)),
            ("border-style", kw("solid")),
            ("border-radius", px(t["chip_r"])),
            ("transition", trans("background-color", t["ms"], t["ease"]))]))
        R.append(rule(sel((part, ("focused",))), [
            ("color", hexc(acc)),
            ("background-color", hexc(acc, t["chip_fill"])),
            ("border-color", hexc(acc, 0.85))]))

    # ---- the app row ----------------------------------------------------
    # No tile chrome anywhere: logos sit directly on the wallpaper.
    R.append(rule(sel("dock"), [("background-color", rgba(0, 0, 0, 0))]))
    R.append(rule(sel("card"), [
        ("background-color", rgba(0, 0, 0, 0)),
        ("border-style", kw("none")),
        ("border-width", px(0)),
        ("box-shadow", none_shadow()),
        ("isolation", kw("isolate")),
        ("transition", trans("background-color", t["ms"], t["ease"]))]))
    R.append(rule(sel("card"), [("overflow", kw("visible"))]))
    R.append(rule(sel(("card", ("focused",))), t["card_focused"]))

    # focus frame: the one place each variant speaks in its own voice
    R.append(rule(sel("focus"), t["focus_rest"]))
    R.append(rule(sel(("focus", ("focused",))), t["focus_on"]))

    R += icon_rules(t["icon_bright"], t["icon_contrast"])

    # decorative mark scale: big floating logos instead of small tiled ones
    R.append(rule(sel("card", "icon"), [("transform", scale(t["mark"]))]))
    R.append(rule(sel("card", ("icon", ("wide",))), [("transform", scale(t["mark_wide"]))]))
    R.append(rule(sel("card", ("icon", ("glyph",))), [("transform", scale(t["mark_glyph"]))]))

    # labels: only the focused app is named
    R.append(rule(sel("label"), [
        ("color", rgba(0, 0, 0, 0)),
        ("text-shadow", none_shadow())]))
    R.append(rule(sel(("label", ("focused",))), [
        ("color", hexc(t["label_on"])),
        ("font-weight", kw(t["label_w"])),
        ("letter-spacing", px(t["label_ls"])),
        ("text-transform", kw(t["label_tt"])),
        ("text-shadow", shadow([(0, 1, 8, 0, hexc(t["scrim"], 0.88))]))]))

    # ---- all apps / inputs panels ---------------------------------------
    R.append(rule(sel("library"), [("background-color", hexc(t["ground"], 0.96))]))
    R.append(rule(sel("library-panel"), [
        ("background-color", hexc(t["panel"])),
        ("border-color", hexc(faint, 0.16)),
        ("border-width", px(1)),
        ("border-style", kw("solid")),
        ("border-radius", px(t["panel_r"]))]))
    R.append(rule(sel("library-close"), [
        ("color", hexc(dim_ink)),
        ("background-color", rgba(0, 0, 0, 0)),
        ("border-color", hexc(faint, 0.20))]))
    R.append(rule(sel(("library-close", ("focused",))), [
        ("color", hexc(acc)), ("border-color", hexc(acc, 0.9))]))

    for part in ("library-row", "input-row", "input-tile"):
        R.append(rule(sel(part), [
            ("color", hexc(ink)),
            ("background-color", hexc(t["row"])),
            ("border-color", rgba(0, 0, 0, 0)),
            ("border-width", px(1)),
            ("border-style", kw("solid")),
            ("border-radius", px(t["row_r"])),
            ("transition", trans("background-color", t["ms"], t["ease"]))]))
        R.append(rule(sel((part, ("focused",))), [
            ("color", hexc(ink)),
            ("background-color", hexc(acc, t["row_fill"])),
            ("border-color", hexc(acc, 0.75))]))

    R.append(rule(sel("inputs"), [("background-color", hexc(t["panel"]))]))
    R.append(rule(sel("input-shelf"), [("background-color", rgba(0, 0, 0, 0))]))
    R.append(rule(sel("input-status"), [("color", hexc(faint))]))
    R.append(rule(sel(("input-status", ("connected",))), [("color", hexc(acc))]))
    R.append(rule(sel(("input-status", ("disconnected",))), [("color", hexc(faint, 0.55))]))

    if t.get("classic"):
        # Under classic-motion-v1 the engine owns the motion on these parts and
        # rejects an author transition on any of them. Decorative icon scale and
        # the card isolation/overflow pair need scenic-grid, which classic is not.
        ENGINE_OWNED = {"card", "focus", "label", "shortcut", "input-tile"}
        out = []
        for r in R:
            last = r["selector"][-1]["part"]
            parts = {tok["part"] for tok in r["selector"]}
            if any(d["value"].get("type") == "scale" for d in r["declarations"]):
                continue
            if last == "card" and len(r["declarations"]) == 1 and \
               r["declarations"][0]["property"] in ("overflow", "isolation"):
                continue
            if parts & ENGINE_OWNED:
                r = dict(r, declarations=[d for d in r["declarations"]
                                          if d["property"] != "transition"])
                if not r["declarations"]:
                    continue
            out.append(r)
        R = out
    return R


# ---------------------------------------------------------------- the four
def ribbon(bottom, card_h, gap, skew, lift, icon_scale):
    return {"left": 112, "right": 112, "bottom": bottom, "cardHeight": card_h,
            "gap": gap, "skewDeg": skew, "focusLift": lift, "iconScale": icon_scale,
            "shortcuts": "header", "edgeNavigation": "wrap",
            "labels": "focused-above", "showClock": True}


THEMES = [
 dict(slug="shinobi-naruto", art="naruto",
      title="Shinobi · Kurama",
      blurb="Naruto. A warm carousel dissolving between scenes, with a focus that flares.",
      ground="#0B0907", scrim="#070504", scrim_a=0.58, panel="#15100B", row="#1C150E",
      ink="#FBF3E6", dim_ink="#A8927A", faint="#6B5A46", accent="#FF9622",
      label_on="#FFD9A3",
      clock_px=92, clock_w="400", clock_ls=2, date_px=26, date_ls=3, date_tt="uppercase",
      label_w="500", label_ls=3, label_tt="uppercase",
      chip_r=14, chip_fill=0.18, panel_r=18, row_r=12, row_fill=0.22,
      ms=180, ease="ease-out",
      icon_bright=1.75, icon_contrast=5,
      mark=1.55, mark_wide=1.85, mark_glyph=1.30,
      # focus flares warm
      card_focused=[("background-color", hexc("#FF9622", 0.10))],
      focus_rest=[("border-color", rgba(0, 0, 0, 0)), ("border-width", px(2)),
                  ("border-style", kw("solid")), ("border-radius", px(16)),
                  ("box-shadow", none_shadow()),
                  ("transition", trans("box-shadow", 180, "ease-out"))],
      focus_on=[("border-color", hexc("#FF9622", 0.92)),
                ("box-shadow", shadow([(0, 0, 18, 1, hexc("#FF9622", 0.58))]))],
      dim=0.10, ribbon=ribbon(104, 140, 26, 0, 12, 0.78), use_ribbon=True),

 dict(slug="shinobi-sasuke", art="sasuke",
      title="Shinobi · Chidori",
      blurb="Sasuke. A cold carousel, a hard one-pixel edge, no glow. It snaps.",
      ground="#06070B", scrim="#04050A", scrim_a=0.60, panel="#0D0F16", row="#141723",
      ink="#EAF1F8", dim_ink="#6E7E93", faint="#44506A", accent="#A8DBFF",
      label_on="#A8DBFF",
      clock_px=92, clock_w="400", clock_ls=4, date_px=24, date_ls=4, date_tt="uppercase",
      label_w="500", label_ls=4, label_tt="uppercase",
      chip_r=2, chip_fill=0.14, panel_r=4, row_r=2, row_fill=0.16,
      ms=90, ease="linear",
      icon_bright=1.90, icon_contrast=6,
      mark=1.50, mark_wide=1.80, mark_glyph=1.25,
      # precision: a single hard pixel, zero blur, square corners
      card_focused=[("background-color", hexc("#A8DBFF", 0.07))],
      focus_rest=[("border-color", rgba(0, 0, 0, 0)), ("border-width", px(1)),
                  ("border-style", kw("solid")), ("border-radius", px(0)),
                  ("box-shadow", none_shadow()),
                  ("transition", trans("border-color", 90, "linear"))],
      focus_on=[("border-color", hexc("#CFEAFF", 1.0)),
                ("box-shadow", none_shadow())],
      dim=0.08, ribbon=ribbon(112, 132, 20, -8, 0, 0.80), use_ribbon=True),

 dict(slug="shinobi-itachi", art="itachi",
      title="Shinobi · Genjutsu",
      blurb="Itachi. Five crimson scenes dissolving on black. Focus recedes rather than lights.",
      ground="#040203", scrim="#030102", scrim_a=0.52, panel="#0D0608", row="#140A0C",
      ink="#FFFFFF", dim_ink="#8A7B7E", faint="#5A4A4D", accent="#A3132A",
      label_on="#E8DEE0",
      clock_px=104, clock_w="400", clock_ls=6, date_px=24, date_ls=5, date_tt="uppercase",
      label_w="400", label_ls=5, label_tt="uppercase",
      chip_r=0, chip_fill=0.26, panel_r=0, row_r=0, row_fill=0.28,
      ms=240, ease="ease-in-out",
      icon_bright=1.80, icon_contrast=6,
      mark=1.70, mark_wide=2.00, mark_glyph=1.35,
      # inversion: the focused card pulls a veil over itself and takes the only colour
      card_focused=[("background-color", hexc("#040203", 0.55))],
      focus_rest=[("border-color", rgba(0, 0, 0, 0)), ("border-width", px(1)),
                  ("border-style", kw("solid")), ("border-radius", px(0)),
                  ("box-shadow", none_shadow()),
                  ("transition", trans("box-shadow", 240, "ease-in-out"))],
      focus_on=[("border-color", hexc("#A3132A", 1.0)),
                ("box-shadow", shadow([(0, 0, 16, 0, hexc("#A3132A", 0.62))]))],
      dim=0.0, ribbon=None, use_ribbon=False),

 dict(slug="shinobi-kakashi", art="kakashi",
      title="Shinobi · Raikiri",
      blurb="Kakashi. A cool carousel, wide spacing, a single cyan cut under the focus.",
      ground="#0A0C0E", scrim="#06080A", scrim_a=0.56, panel="#101417", row="#171C21",
      ink="#E6EDF2", dim_ink="#8795A1", faint="#4E5B66", accent="#5FE3F0",
      label_on="#9BEEF7",
      clock_px=88, clock_w="400", clock_ls=1, date_px=25, date_ls=2, date_tt="none",
      label_w="500", label_ls=2, label_tt="none",
      chip_r=8, chip_fill=0.14, panel_r=10, row_r=8, row_fill=0.18,
      ms=160, ease="ease",
      icon_bright=1.60, icon_contrast=4,
      mark=1.48, mark_wide=1.78, mark_glyph=1.22,
      # a cut, not a halo: the glow is offset downward so it reads as an underline
      card_focused=[("background-color", rgba(0, 0, 0, 0))],
      focus_rest=[("border-color", rgba(0, 0, 0, 0)), ("border-width", px(1)),
                  ("border-style", kw("solid")), ("border-radius", px(0)),
                  ("box-shadow", none_shadow()),
                  ("transition", trans("box-shadow", 160, "ease"))],
      focus_on=[("border-color", hexc("#5FE3F0", 0.34)),
                ("box-shadow", shadow([(0, 8, 12, 0, hexc("#5FE3F0", 0.52))]))],
      dim=0.14, ribbon=ribbon(88, 128, 30, 0, 6, 0.72), use_ribbon=True),
]

# Each theme ships a 20s seamless loop as the living wallpaper, with the
# still as the fallback the launcher shows before the video is verified.
# 1080p, not 4K. The launcher gives a theme 60 seconds TOTAL to download its
# whole package; an 11.5 MB 4K loop needed ~1.6 Mbps sustained and timed out.
# ~3.6 MB needs about 480 kbps, roughly a sevenfold margin.
VIDEO = {
    "shinobi-naruto":  ("naruto-carousel-1080p.mp4",  "1080p", 1920, 1080),
    "shinobi-sasuke":  ("sasuke-carousel-1080p.mp4",  "1080p", 1920, 1080),
    "shinobi-kakashi": ("kakashi-carousel-1080p.mp4", "1080p", 1920, 1080),
    "shinobi-itachi":  ("itachi-carousel-1080p.mp4",  "1080p", 1920, 1080),
}
for _t in THEMES:
    _v = VIDEO.get(_t["slug"])
    if _v:
        _t["video"] = dict(file=_v[0], quality=_v[1], w=_v[2], h=_v[3])

# Classic motion is a different trade, not a video feature: the engine drives
# the row glide, edge bump and card zoom, but it needs dock-grid, so the
# floating oversized marks and the per-theme focus timing both go away.
_classic = dict(THEMES[2])
_classic.update(
    slug="shinobi-itachi-classic",
    title="Shinobi \u00b7 Genjutsu (Classic)",
    blurb="The Itachi carousel, with the launcher's own glide and card-zoom "
          "motion instead of floating marks.",
    classic=True, use_ribbon=False, ribbon=None,
    video=dict(file="itachi-carousel-1080p.mp4", quality="1080p", w=1920, h=1080))
THEMES.append(_classic)

# ---------------------------------------------------------------- validation
LIM = dict(rules=512, declarations=4096, bundleBytes=131072, descriptorBytes=65536,
           assetBytes=2097152, totalAssetBytes=6291456, assets=16)

def validate(name, rules_doc, descriptor):
    errs = []
    rs = rules_doc["rules"]
    if len(rs) > LIM["rules"]:
        errs.append(f"{len(rs)} rules > 512")
    nd = sum(len(r["declarations"]) for r in rs)
    if nd > LIM["declarations"]:
        errs.append(f"{nd} declarations > 4096")
    for r in rs:
        if len(r["selector"]) > 3:
            errs.append("selector has >3 part tokens")
        for tok in r["selector"]:
            if len(tok["states"]) > 3:
                errs.append(f"{tok['part']} has >3 states")
        props = [d["property"] for d in r["declarations"]]
        if len(props) != len(set(props)):
            errs.append(f"duplicate property in rule {r['selector'][0]['part']}")
        if len(props) > 64:
            errs.append("rule has >64 declarations")
        for d in r["declarations"]:
            v, p = d["value"], d["property"]
            if v.get("type") == "length" and p in ("border-radius", "border-width",
                                                   "letter-spacing"):
                if not 0 <= v["value"] <= 32:
                    errs.append(f"{p} {v['value']} outside 0-32")
            if p == "font-size" and not 22 <= v["value"] <= 176:
                errs.append(f"font-size {v['value']} outside 22-176")
            if p == "font-size" and r["selector"][-1]["part"] not in ("clock", "date"):
                errs.append("font-size on a part other than clock/date")
            if v.get("type") == "shadow":
                for it in v["items"]:
                    if not -24 <= it["x"] <= 24 or not -24 <= it["y"] <= 24:
                        errs.append(f"{p} offset out of -24..24")
                    if not 0 <= it["blur"] <= 40:
                        errs.append(f"{p} blur {it['blur']} out of 0..40")
                    if not 0 <= it["spread"] <= 8:
                        errs.append(f"{p} spread {it['spread']} out of 0..8")
                if not 1 <= len(v["items"]) <= 3:
                    errs.append(f"{p} has {len(v['items'])} shadows, need 1-3")
            if v.get("type") == "filter":
                if len(v["functions"]) > 4:
                    errs.append("filter has >4 functions")
                for fn in v["functions"]:
                    hi = {"grayscale": 1, "invert": 1, "brightness": 2, "contrast": 10}[fn["name"]]
                    if not 0 <= fn["amount"] <= hi:
                        errs.append(f"filter {fn['name']} {fn['amount']} out of 0..{hi}")
            if v.get("type") == "scale" and not 1 <= v["amount"] <= 2:
                errs.append(f"scale {v['amount']} out of 1..2")
            if v.get("type") == "transition":
                if v["property"] not in ("color", "background-color", "border-color",
                                         "box-shadow"):
                    errs.append(f"transition property {v['property']} not allowed")
                if not 0 <= v["duration"] <= 500:
                    errs.append(f"transition {v['duration']}ms out of 0..500")
            if v.get("type") == "gradient":
                if not 2 <= len(v["stops"]) <= 8:
                    errs.append("gradient needs 2-8 stops")
                if not 0 <= v["angle"] <= 360:
                    errs.append("gradient angle out of 0..360")
            if v.get("type") == "keyword" and p == "font-weight":
                if v["value"] not in ("400", "500", "600", "700"):
                    errs.append(f"font-weight {v['value']} not allowed")
    # ribbon bounds
    lay = descriptor["layout"]
    rb = lay.get("ribbon")
    if rb:
        b = {"left": (64, 640), "right": (32, 320), "bottom": (0, 200),
             "cardHeight": (96, 240), "gap": (0, 64), "skewDeg": (-18, 18),
             "focusLift": (0, 64), "iconScale": (0.4, 1)}
        for k, (lo, hi) in b.items():
            if not lo <= rb[k] <= hi:
                errs.append(f"ribbon.{k}={rb[k]} outside {lo}..{hi}")
        if rb["labels"] == "below" and rb["bottom"] < 64:
            errs.append("below labels need bottom>=64")
        cw = (1920 - rb["left"] - rb["right"] - (lay["columns"] - 1) * rb["gap"]) / lay["columns"]
        if cw < 64:
            errs.append(f"computed card width {cw:.0f} < 64")
        if cw > 360:
            errs.append(f"computed card width {cw:.0f} > 360")
    if lay["columns"] > 5:
        errs.append("decorative icon scale needs <=5 columns")
    if lay.get("allowColumnOverride") is not False:
        errs.append("decorative icon scale needs allowColumnOverride false")
    return errs


# ---------------------------------------------------------------- emit
LICENSE = """Shinobi theme family for Clean Your TV (LG webOS)

This is a personal, non-commercial fan theme. It is not a single-licence
work, and it is not offered under an open licence. Read it as two parts.

1. THE THEME CODE
   The stylesheets, descriptors and build scripts are the work of
   Chrisstilez and may be reused under CC BY-SA 4.0:
   https://creativecommons.org/licenses/by-sa/4.0/legalcode

2. THE WALLPAPER ARTWORK AND THE LOOPS DERIVED FROM IT
   NOT covered by the above. Each wallpaper is third-party fan artwork
   obtained from wallhaven.cc, re-cropped, colour-graded and animated into
   a short loop for this theme. Copyright remains with the original
   artists. They are included here for personal use on the author's own
   television, on the same footing as the fan themes already published by
   the Clean Your TV project.

   No permission is granted to redistribute the artwork. If you are an
   artist and recognise your work here, open an issue on the repository
   and it will be removed.

NARUTO and its characters are the property of Masashi Kishimoto, Shueisha,
TV Tokyo, Studio Pierrot and VIZ Media. This package is not affiliated
with, endorsed by or sponsored by any of them.
"""

CREDITS = """CREDITS -- Shinobi theme family
================================

Wallpaper artwork -- THIRD PARTY
--------------------------------
Sourced from wallhaven.cc. Each entry links the page the file came from,
where the uploader and any artist attribution are recorded. Every image was
cropped to 16:9, colour-graded for a television launcher (the lower band is
darkened so white application marks stay legible) and assembled into a
seamless crossfade carousel. Copyright remains with the original artists.

__SOURCES__

The Classic variant reuses the Genjutsu carousel.

Stylesheets, grading and motion
-------------------------------
Original work by Chrisstilez, authored against the published Clean Your TV
Theme API v1 contract. The grading and loop pipeline is in source/ and is
reproducible from the linked originals.

Application logos
-----------------
Logos on the home screen are the TV's own installed application images. The
theme applies CSS filters to them at display time; the original image
sources are never modified or redistributed.

Affiliation
-----------
Unofficial, non-commercial fan tribute. The variant names reference
characters from the NARUTO series. Not affiliated with, endorsed by or
sponsored by Masashi Kishimoto, Shueisha, TV Tokyo, Studio Pierrot, VIZ
Media or any related entity. All trade marks belong to their owners.

Prior art
---------
Clean Your TV by Razdva122 -- https://github.com/Razdva122/clean-your-tv-lg-webos
The monochrome application-mark filter technique follows the approach used
in that project's own Itachi theme, under its MIT licence.
"""


def credits_text():
    """CREDITS must list every image actually shipped, not a stale handful."""
    names = {"naruto": 'shinobi-naruto   "Kurama"  ',
             "sasuke": 'shinobi-sasuke   "Chidori" ',
             "itachi": 'shinobi-itachi   "Genjutsu"',
             "kakashi": 'shinobi-kakashi  "Raikiri" '}
    sets = json.load(open(os.path.join(HERE, "wh", "car", "sets.json")))["sets"]
    lines = []
    for theme in ("naruto", "sasuke", "itachi", "kakashi"):
        lines.append(f"  {names[theme]}")
        for i in sets[theme]:
            lines.append(f"      https://wallhaven.cc/w/{i}")
        lines.append("")
    return CREDITS.replace("__SOURCES__", "\n".join(lines).rstrip())


def main():
    # Only the generated parts are rebuilt; .git, README and source/ are left alone.
    rel = os.path.join(REPO, "releases")
    if os.path.isdir(rel):
        shutil.rmtree(rel)
    os.makedirs(rel, exist_ok=True)

    commit = sys.argv[1] if len(sys.argv) > 1 else None
    collection = []
    problems = 0

    for t in THEMES:
        slug = t["slug"]
        d = os.path.join(REPO, "releases", slug, VERSION)
        os.makedirs(os.path.join(d, "assets"))

        shutil.copy(os.path.join(ART, f"{t['art']}-1080.jpg"),
                    os.path.join(d, "assets", "wallpaper.jpg"))
        shutil.copy(os.path.join(ART, f"{t['art']}-preview.jpg"),
                    os.path.join(d, "assets", "preview.jpg"))
        vid = None
        v = t.get("video")
        if v:
            rel = f"assets/wallpaper-{v['quality']}.mp4"
            shutil.copy(os.path.join(HERE, "video", v["file"]),
                        os.path.join(d, rel))
            vid = {"rel": rel, "quality": v["quality"], "w": v["w"], "h": v["h"]}

        for fn, body in (("LICENSE.txt", LICENSE), ("CREDITS.txt", credits_text())):
            with open(os.path.join(d, fn), "w") as f:
                f.write(body)

        rules_doc = {"schemaVersion": 1, "rules": build_rules(t)}
        rp = os.path.join(d, "rules.json")
        with open(rp, "w") as f:
            json.dump(rules_doc, f, separators=(",", ":"))

        if t.get("classic"):
            layout = {"preset": "dock-grid", "columns": 5, "spacingScale": 1,
                      "textScale": 1, "focusScale": 1.1,
                      "allowColumnOverride": False, "motion": "classic"}
            caps = ["classic-motion-v1", "modern-icon-css-v1"]
        else:
            layout = {"preset": "scenic-grid", "columns": 5, "spacingScale": 1,
                      "textScale": 1, "focusScale": 1.1,
                      "allowColumnOverride": False}
            caps = ["modern-icon-css-v1"]
            if t["use_ribbon"]:
                layout["ribbon"] = t["ribbon"]
                caps.insert(0, "ribbon-layout-v1")

        def meta(rel):
            p = os.path.join(d, rel)
            return {"path": rel, "size": os.path.getsize(p), "sha256": sha256(p)}

        wall, prev = meta("assets/wallpaper.jpg"), meta("assets/preview.jpg")
        desc = {
            "schemaVersion": 1, "themeApiVersion": 1,
            "id": f"github:{OWNER.lower()}/{REPONAME}:{slug}",
            "title": t["title"], "description": t["blurb"],
            "author": {"name": OWNER, "url": f"https://github.com/{OWNER}"},
            "themeVersion": VERSION,
            "layout": layout,
            "defaults": {"wallpaperAssetId": "wallpaper", "dim": t["dim"],
                         "accent": t["accent"]},
            "assets": [
                dict(id="wallpaper", mediaType="image/jpeg", width=1920, height=1080, **wall),
                dict(id="preview", mediaType="image/jpeg", width=960, height=540, **prev),
            ],
            "previewAssetId": "preview",
            "rules": meta("rules.json"),
            "license": {"identifier": "LicenseRef-Personal-Fan-Theme",
                        "textPath": "LICENSE.txt",
                        "creditsPath": "CREDITS.txt"},
            "source": {"repository": f"https://github.com/{OWNER}/{REPONAME}"},
            "requires": {"minimumHomeVersion": "1.7.0", "capabilities": caps},
            "documents": [meta("LICENSE.txt"), meta("CREDITS.txt")],
        }
        if vid:
            desc["requires"]["capabilities"] = caps + ["video-wallpaper-v1"]
            desc["wallpaperVideo"] = {"variants": [dict(
                quality=vid["quality"], mediaType="video/mp4",
                width=vid["w"], height=vid["h"], **meta(vid["rel"]))]}
        if commit:
            desc["source"]["commit"] = commit

        # The launcher requires source = exactly {repository, commit} with a
        # 40-hex commit, and rejects anything else as manifest-invalid.
        errs = validate(slug, rules_doc, desc)
        if set(desc["source"]) != {"repository", "commit"}:
            errs.append(f"source keys {sorted(desc['source'])} "
                        "must be exactly repository + commit")
        elif not re.fullmatch(r"[a-f0-9]{40}", desc["source"]["commit"] or ""):
            errs.append("source.commit must be a 40-character hex sha")
        if desc["id"].split(":")[1] != desc["source"]["repository"][19:].lower():
            errs.append("id owner/repo must match source.repository")
        blob = json.dumps(desc, indent=2)
        if len(blob) > LIM["descriptorBytes"]:
            errs.append(f"descriptor {len(blob)}B > 65536")
        if os.path.getsize(rp) > LIM["bundleBytes"]:
            errs.append(f"rules {os.path.getsize(rp)}B > 131072")
        for a in desc["assets"]:
            if a["size"] > LIM["assetBytes"]:
                errs.append(f"asset {a['id']} {a['size']}B > 2 MiB")
        tot = sum(a["size"] for a in desc["assets"])
        if tot > LIM["totalAssetBytes"]:
            errs.append(f"assets total {tot}B > 6 MiB")
        if vid:
            vv = desc["wallpaperVideo"]["variants"][0]
            cap = 12582912 if vv["quality"] == "4k" else 4194304
            need = (3840, 2160) if vv["quality"] == "4k" else (1920, 1080)
            if vv["size"] > cap:
                errs.append(f"video {vv['size']}B > {cap}B for {vv['quality']}")
            if (vv["width"], vv["height"]) != need:
                errs.append(f"video {vv['width']}x{vv['height']} must be "
                            f"{need[0]}x{need[1]} for {vv['quality']}")
            if not vv["path"].endswith(".mp4"):
                errs.append("video path must end .mp4")
            if "video-wallpaper-v1" not in desc["requires"]["capabilities"]:
                errs.append("wallpaperVideo without video-wallpaper-v1")
            if desc["defaults"]["wallpaperAssetId"] is None:
                errs.append("video requires a still wallpaperAssetId")

        with open(os.path.join(d, "cytv-theme.json"), "w") as f:
            f.write(blob + "\n")

        # Collection entries carry exactly the five keys the launcher's
        # validateCollection() accepts; path is relative to this file.
        rel_path = f"releases/{slug}/{VERSION}/cytv-theme.json"
        collection.append({"id": desc["id"], "title": t["title"],
                           "themeVersion": VERSION, "path": rel_path,
                           "sha256": sha256(os.path.join(d, "cytv-theme.json"))})

        pkgtotal = (tot + os.path.getsize(rp)
                    + sum(d_["size"] for d_ in desc["documents"])
                    + (desc["wallpaperVideo"]["variants"][0]["size"] if vid else 0))
        # 60s total budget; refuse anything that would need an unreasonable rate
        if pkgtotal * 8 / 60 / 1000 > 900:
            errs.append(f"package {pkgtotal:,}B needs "
                        f"{pkgtotal*8/60/1000:.0f} kbps to beat the 60s download "
                        "budget; keep it under 900 kbps")
        flag = "OK " if not errs else "ERR"
        print(f"{flag} {slug:17} rules={len(rules_doc['rules']):3} "
              f"decls={sum(len(r['declarations']) for r in rules_doc['rules']):4} "
              f"bundle={os.path.getsize(rp):6}B desc={len(blob):5}B "
              f"assets={tot:7}B "
              f"{'classic' if t.get('classic') else ('ribbon ' if t['use_ribbon'] else 'scenic ')} "
              f"video={(desc['wallpaperVideo']['variants'][0]['size'] if vid else 0):>9,}B "
              f"pkg={pkgtotal/1048576:4.1f}MiB needs {pkgtotal*8/60/1000:4.0f}kbps/60s")
        for e in errs:
            problems += 1
            print(f"      ! {e}")

    with open(os.path.join(REPO, "cytv-themes.json"), "w") as f:
        json.dump({"schemaVersion": 1,
                   "repository": f"https://github.com/{OWNER}/{REPONAME}",
                   "themes": collection}, f, indent=2)
        f.write("\n")

    print("\nPROBLEMS:", problems)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
