# Shinobi — a dark theme family for Clean Your TV (LG webOS)

Five co-installable themes for [Clean Your TV](https://github.com/Razdva122/clean-your-tv-lg-webos).
Each one is a **living wallpaper**: a 20-second seamless loop that drifts
slowly across the artwork, with a still as the fallback.

| Variant | Who | Focus behaviour | Layout |
|---|---|---|---|
| **Kurama** | Naruto | flares — amber ring and a soft bloom | ribbon |
| **Chidori** | Sasuke | snaps — one hard pixel, no glow, 90 ms | ribbon, skewed −8° |
| **Genjutsu** | Itachi | recedes — the card veils itself, crimson hairline | scenic-grid |
| **Raikiri** | Kakashi | cuts — a cyan glow offset below the card | ribbon |
| **Genjutsu (Classic)** | Itachi | the launcher's own glide and card zoom | dock-grid + classic motion |

The first four drop all tile chrome and scale application marks up so the
logos float directly on the wallpaper, naming only the focused app. The
Classic variant trades that for the engine's built-in motion, which needs
`dock-grid` and therefore cannot carry oversized marks.

## Install

In Clean Your TV: **Themes → Add from URL**, and paste the repository URL.
It resolves the current commit itself and offers every variant:

```
https://github.com/Chrisstilez/tv-theme-shinobi
```

To install one on its own, the launcher requires a **commit-pinned** raw
URL — a 40-character commit SHA, never a branch name like `main`:

```
https://raw.githubusercontent.com/Chrisstilez/tv-theme-shinobi/<40-char-commit-sha>/releases/<variant>/2.0.0/cytv-theme.json
```

Variants: `shinobi-naruto`, `shinobi-sasuke`, `shinobi-itachi`,
`shinobi-kakashi`, `shinobi-itachi-classic`.

## Notes

* **Stills are 1920×1080, video is 4K.** Some webOS builds reject
  3840×2160 *still* images with `Theme image dimensions mismatch` while
  accepting 4K video happily. Genjutsu ships a 1080p loop because its
  source artwork is 1080p; upscaling it would only waste bitrate.
* **The loops are seamless by construction.** A constant-size crop pans
  across a 12 % larger frame on cosines at 1× and 2× the period, both of
  which return to zero at `t=0` and `t=T`, so the last frame equals the
  first. No cut, no reverse-and-concatenate.
* **Focus-frame shadows are single-layer and tight.** The upstream docs
  warn that a blurred shadow on a part that repaints every keypress costs
  roughly two frames per press on a 4K panel.
* **`video-wallpaper-v1` must be declared whenever `wallpaperVideo` is
  present**, or the TV rejects the package with `api-unsupported`.

## Reproducing

`source/grade.py` crops and colour-grades the originals, `source/build-video.py`
builds the loops, and `source/build.py` emits and validates the descriptors
against the Theme API v1 contract. `source/make-art.py` renders the original
abstract wallpapers shipped in 1.x.

## Licence and artwork

**This is a personal fan theme and is not a single-licence work.** The theme
code is CC BY-SA 4.0. The wallpapers are **third-party fan artwork from
wallhaven.cc**, re-cropped, graded and animated here; copyright remains with
the original artists and no redistribution right is granted. Every source is
linked in `CREDITS.txt`. If you are an artist and recognise your work, open
an issue and it will be removed.

Not affiliated with, endorsed by or sponsored by the rights holders of NARUTO.
