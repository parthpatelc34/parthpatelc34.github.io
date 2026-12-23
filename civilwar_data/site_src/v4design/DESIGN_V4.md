# Dyer's Compendium: v4design spec

This design takes cues from the system aesthetic of apple.com and the Human Interface Guidelines: system type, a neutral palette, translucent materials and restrained motion. It is inspiration only. The site uses no Apple logo, name, imagery or hosted fonts or assets, and the site's own name stays "Dyer's Compendium".

## Type
- Stack: `-apple-system, BlinkMacSystemFont, system-ui, "SF Pro Text"/"SF Pro Display", "Helvetica Neue", Helvetica, Arial, sans-serif`. These are system fonts only; no webfonts are loaded, and Google Fonts was removed.
- Scale (rem): xs .75 · s .8125 · sm .875 · m .9375 · base 1.0625 (17px body) · l 1.1875 · xl 1.5 · 2xl 1.75 · 3xl 2.5 · h1 clamp(2–3) · hero clamp(2.5–4.5).
- Tracking: display -0.022 to -0.035em (tighter as size grows), text -0.01em. No small caps.
- Weights: 400 for text and UI, 600 for headings and labels, 700 for hero, dates and big numbers. Line height: 1.47 for prose, 1.07 for display.

## Color (light / true dark)
| role | light | dark |
|---|---|---|
| background `--paper` | #fbfbfd | #000 |
| surface `--paper-2` | #fff | #1c1c1e |
| secondary surface `--paper-3` | #f5f5f7 | #2c2c2e |
| text `--ink` | #1d1d1f | #f5f5f7 |
| secondary text `--ink-2/3` | #5f5f64 | #a1a1a6 |
| hairline `--rule` | #e5e5ea | #2c2c2e |
| accent link `--accent` | #0066cc | #2997ff |
| button and focus | #0071e3 | #0071e3 / #2997ff |
| control fill `--fill` | rgb(118 118 128/.12) | /.24 |

Data colors (battle red #d70015/#ff6961, skirmish orange, slate, etc.) follow the system-color hues. All text meets WCAG AA (4.5:1), checked by qa_v4/contrast.mjs.

## Space, radius, elevation
- Space: 4, 8, 12, 16, 24, 32, 48, 64.
- Radius: 4 (xs), 8 (sm), 10 (md, segmented), 14 (lg, tiles), 18 (card, sheet), 980 (pill).
- Shadows: a soft two-layer card shadow (`--shadow-1`) and a deep one for floating sheets and popovers (`--sh-3`). Cards have no borders.

## Materials
- `--glass`: white or #1d1d1f at 72% with `backdrop-filter: saturate(180%) blur(20px)`.
- Used on the sticky top nav, sub-nav, mobile menu, map legend, sticky table headers and the detail section nav. Tooltips are dark translucent with a 12px blur.

## Motion
- Durations 150/240/320/500 ms, easing cubic-bezier(.25,.1,.25,1).
- View change: a 6px rise and fade (not on the map, so the canvas stays at 60 fps). Buttons scale to .97 when pressed. Cards lift 2px on hover.
- Honors prefers-reduced-motion.

## Components
- **Nav:** frosted 52px bar; 13px links at 80% ink; a 2px rounded indicator under the active link.
- **Buttons:** pills; the default is a grey fill and primary is #0071e3 with white text (Play, the home CTA).
- **Icon buttons:** circles.
- **Inputs and selects:** grey-fill pills, with a 3px accent focus ring.
- **Segmented controls** (`.seg`, `.seg-pill`, density): a grey track with a white raised thumb.
- **Badges, chips, citations:** fill pills with no borders; Union and Confederate chips are tinted.
- **Cards** (home cards, "This week" panel, legend, help, popovers): white, 18px radius, soft shadow.
- **Tables:** frosted sticky headers in 12px semibold grey, hairline rows, hover in #f5f5f7. Pager and A–Z buttons are pills, and the current one is inverted.
- **Detail:** large bold title, fact tiles as grey 14px rounded tiles, segmented tabs, circular timeline dots with a background halo, company chips as pills.
- **Drawer and sheets:** 18px radius and a deep shadow; the scrim is blurred.
