# Shinobi — a dark theme family for Clean Your TV (LG webOS)

Five co-installable themes for [Clean Your TV](https://github.com/Razdva122/clean-your-tv-lg-webos).
Each one is a **carousel**: four or five images that hold, dissolve into the
next, and loop back into the first, with a still as the fallback.

| Variant | Who | Focus behaviour | Layout |
|---|---|---|---|
| **Kurama** | Naruto | flares — amber ring and a soft bloom | ribbon · 4 images |
| **Chidori** | Sasuke | snaps — one hard pixel, no glow, 90 ms | ribbon, skewed −8° · 5 images |
| **Genjutsu** | Itachi | recedes — the card veils itself, crimson hairline | scenic-grid · 5 images |
| **Raikiri** | Kakashi | cuts — a cyan glow offset below the card | ribbon · 5 images |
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
https://raw.githubusercontent.com/Chrisstilez/tv-theme-shinobi/<40-char-commit-sha>/releases/<variant>/4.0.0/cytv-theme.json
```

Variants: `shinobi-naruto`, `shinobi-sasuke`, `shinobi-itachi`,
`shinobi-kakashi`, `shinobi-itachi-classic`.

## Notes

* **Everything is 1920×1080, and that is a download decision, not a
  quality one.** The launcher gives a theme **60 seconds in total** to fetch
  its whole package (`readFile` fails with `Theme download timed out` once
  `Date.now() - started > 60000`). The earlier 4K carousels were ~11.5 MB
  and needed about 1.6 Mbps sustained from GitHub to the TV for the entire
  window — which timed out in practice. At ~3.6 MB a theme needs roughly
  480 kbps, about a sevenfold margin. The builder now refuses any package
  that would need more than 900 kbps.
* Separately, some webOS builds reject 3840×2160 *still* images with
  `Theme image dimensions mismatch` while accepting 4K video, so stills are
  1080p regardless.
* **The loops are seamless by construction.** The chain runs
  `img1 → img2 → … → imgN → img1`, and the output is cut at the exact frame
  the final dissolve completes, so playback restarts on a clean `img1` and
  every image gets equal time. Measured first-to-last frame PSNR is 44–47 dB,
  i.e. codec noise rather than a content jump.
* **Keep the HEAD commit small.** The bare repository URL makes the launcher
  resolve HEAD through `api.github.com/repos/O/R/commits/HEAD` under a 64 KiB
  cap, and that response embeds a per-file patch list. A commit touching ~56
  files returned 134 KB and broke the one-URL install.
* **Focus-frame shadows are single-layer and tight.** The upstream docs
  warn that a blurred shadow on a part that repaints every keypress costs
  roughly two frames per press on a 4K panel.
* **`video-wallpaper-v1` must be declared whenever `wallpaperVideo` is
  present**, or the TV rejects the package with `api-unsupported`.

## Reproducing

`source/grade.py` crops and colour-grades the originals, `source/carousel.py` grades every frame and
builds the carousels, and `source/build.py` emits and validates the descriptors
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
