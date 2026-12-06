# Shinobi — a dark theme family for Clean Your TV (LG webOS)

Four co-installable themes for [Clean Your TV](https://github.com/Razdva122/clean-your-tv-lg-webos).
One layout language, four temperaments. Every variant is dark, drops all tile
chrome, scales application marks up so the logos float directly on the
wallpaper, and names only the focused app.

| Variant | Mood | Focus behaviour |
|---|---|---|
| **Shinobi · Kurama** | ember light from below, warm | flares — amber ring and a soft glow |
| **Shinobi · Chidori** | cold violet dark, slight blade lean | snaps — one hard pixel, no glow, 90 ms |
| **Shinobi · Genjutsu** | crimson haze over near-black | recedes — the card veils itself, crimson hairline |
| **Shinobi · Raikiri** | slate and fog, wide spacing | cuts — a cyan glow offset below the card |

## Install

In Clean Your TV: **Themes → Add from URL**, and paste the repository URL.
It resolves the current commit itself and offers all four:

```
https://github.com/Chrisstilez/tv-theme-shinobi
```

To install one variant on its own, the launcher requires a **commit-pinned**
raw URL — a 40-character commit SHA, never a branch name like `main`:

```
https://raw.githubusercontent.com/Chrisstilez/tv-theme-shinobi/<40-char-commit-sha>/releases/<variant>/1.0.0/cytv-theme.json
```

Variants are `shinobi-naruto`, `shinobi-sasuke`, `shinobi-itachi`,
`shinobi-kakashi`. All four install side by side, so you can switch between
them on the TV.

## Notes

* Wallpapers are **1920×1080**. Some webOS builds reject 3840×2160 *still*
  images with `Theme image dimensions mismatch`, while accepting 4K video.
* Three variants use `ribbon-layout-v1`; **Genjutsu** uses a plain
  `scenic-grid`, matching the recipe already proven on webOS 11.x.
* Focus-frame shadows are deliberately single-layer and tight. A blurred
  shadow on a part that repaints every keypress costs frames on a 4K panel.

## Reproducing

`source/make-art.py` renders the four wallpapers from layered CSS gradients
and SVG via headless Chrome. `source/build.py` emits and validates the theme
descriptors against the published Theme API v1 contract. No third-party
images are used or required.

## Licence

CC BY-SA 4.0 — see `LICENSE.txt` in any release. Unofficial fan tribute;
contains no material from the NARUTO series and is not affiliated with its
rights holders. See `CREDITS.txt`.
