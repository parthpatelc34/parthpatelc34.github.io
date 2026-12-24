# Dyer's Compendium: v4design spec

This design follows Apple's Human Interface Guidelines (Foundations: layout, typography, color, materials, motion, accessibility, dark mode; Components: buttons, pop-up buttons, menus, segmented controls, toggles, search fields, toolbars, sheets). It is inspiration only. The site uses no Apple logo, name, imagery or hosted fonts or assets (no SF Pro or SF Symbols files), and the site's own name stays "Dyer's Compendium". Icons are the site's own inline SVG sprite in head.html.

All tokens live in `head.html :root`. Shared control styles live in `modules/apple.css` (section "HIG foundations (v5)"). The area stylesheets `apple-map.css`, `apple-tables.css` and `apple-detail.css` load after it and refine per view. Use tokens, not raw values. Raw px font sizes in modules fail the lint.

## Type
- Stack: `-apple-system, BlinkMacSystemFont, system-ui, "SF Pro Text"/"SF Pro Display", "Helvetica Neue", Helvetica, Arial, sans-serif`. These are system fonts only, with no webfonts. The stack renders as SF on Apple devices.
- The scale follows the HIG text styles (iOS Dynamic Type at "Large"):

| token | px | HIG style | use |
|---|---|---|---|
| `--fs-2xs` | 11 | Caption 2 | the wordmark subtitle; the minimum size |
| `--fs-xs` | 12 | Caption 1 | badges, table headers |
| `--fs-s` | 13 | Footnote | nav, segmented labels, chips |
| `--fs-sm` | 14 | (control) | buttons, fields, pop-ups, menus, notes (`--ctl-fs`) |
| `--fs-m` | 15 | Subheadline | table cells, secondary prose |
| `--fs-callout` | 16 | Callout | the wordmark |
| `--fs-base` | 17 | Body | prose, menu-sheet rows |
| `--fs-l` | 20 | Title 3 | card titles, sheet titles |
| `--fs-xl` | 22 | Title 2 | section headings |
| `--fs-2xl` | 28 | Title 1 | page titles (`.v-title`, a view's first h2) |
| `--fs-3xl` | 34 | Large Title | big dates |
| `--fs-h1`, `--fs-hero` | clamp | | home hero |

- Weights: `--fw-ui` 400 for text and controls, `--fw-ui-m` 500 for segment labels and emphasis, `--fw-ui-b` 600 for headings and labels, `--fw-title` 700 for page titles and big numbers. No Light or Thin weights.
- Tracking tightens as size grows: `--track-ui` -0.006em (controls), `--track-text` -0.01em (body), `--track-title` -0.018em, `--track-display` -0.022em. No small caps.
- Line height: `--lh-prose` 1.47, `--lh-ui` 1.3, `--lh-title` 1.2, `--lh-display` 1.1.
- **Figures:** numbers that update in place (counts, dates, the map date, "N engagements in the last 7 days", pager labels, table numbers, search counts) use `font-variant-numeric: tabular-nums`. Use the `.tnum` or `.num` class, or the `data-live` attribute, on any new live number. `.count`, `.cwt-count`, `.cwt-pg-*`, `.bigdate`, `#date`, `#dnote`, `.mt-mute`, `.srch-h`, `td.n` and `time` already have it.

## No layout shift
Controls must not move when text next to them updates.
- Live text uses tabular figures and `white-space: nowrap`.
- Live text sits at the trailing end of its row (`margin-left: auto`). It grows into empty space and never pushes a control along. Otherwise, reserve its width (`min-width` in `ch`) or move it out of the control row.
- A selected state never changes font weight in a horizontal row (top nav, sub-nav, segmented controls). Selection is shown by color, a thumb or an indicator.
- Pop-up buttons keep the width of their widest option, so picking a value never resizes them (`polish.js` sets `min-width` for customizable selects, capped at 352px). A select that opts into `field-sizing: content` is skipped. Opt in only when no control follows it in the row.

## Color (light / true dark)
| role | light | dark |
|---|---|---|
| background `--paper` | #fbfbfd | #000 |
| surface `--paper-2` | #fff | #1c1c1e |
| secondary surface `--paper-3` | #f5f5f7 | #2c2c2e |
| text `--ink` | #1d1d1f | #f5f5f7 |
| secondary text `--ink-2/3` | #5f5f64 | #a1a1a6 |
| hairline `--rule` / `--separator` | #e5e5ea / rgb(60 60 67/.18) | #2c2c2e / rgb(84 84 88/.6) |
| accent link `--accent` (= `--tint`) | #0066cc | #2997ff |
| tinted fill `--tint-2` | accent at 12% | accent at 20% |
| filled button `--btn-bg`, focus `--focus` | #0071e3 | #0071e3 / #2997ff |
| fills `--fill-4` / `--fill` / `--fill-2` / `--fill-1` | grey at 8 / 12 / 16 / 20% | 18 / 24 / 32 / 36% |
| thumb `--thumb` | #fff | #636366 |

- Fills follow the system fill ladder. `--fill` is the resting control. `--fill-2` is hover or open. `--fill-1` is pressed. `--fill-4` is a quiet hover on plain buttons.
- Secondary text stays at #5f5f64 / #a1a1a6, darker than the system secondaryLabel, so it passes 4.5:1. Placeholders use it at full opacity.
- Data colors (battle red, skirmish orange, slate and the rest) follow the system-color hues. Never use color alone to carry meaning: pair it with a label or a shape.
- Use the accent sparingly. It marks links, the one prominent action per view, tinted active filters, the menu highlight and switches.

## Space, rhythm, radius, elevation
- Space (4pt grid): `--sp-0` 2 · `--sp-1` 4 · `--sp-2` 8 · `--sp-3` 12 · `--sp-4` 16 · `--sp-5` 24 · `--sp-6` 32 · `--sp-7` 48 · `--sp-8` 64.
- **Vertical rhythm for a page** (list pages, data, browse):
  - `--rh-page-top` 24 above the title;
  - the page title (`.v-title`, 28/700);
  - `--rh-title` 16;
  - the toolbar (`.cwt-bar`, `.tblbar`);
  - `--rh-bar` 12;
  - the note (`.note`, `.cwt-desc`, at most 72ch and two lines);
  - `--rh-note` 16;
  - the content.
  Sections inside a page start `--rh-section` 32 below the previous block.
- Controls in a row are `--ctl-gap` 8 apart and share one height.
- Radius: 4 (xs), 8 (sm), 10 (md: segmented track, menu-sheet groups), 12 (`--r-menu`), 7 (`--r-menu-item`, concentric inside the menu's 5px padding), 14 (lg: tiles, popovers), 18 (card, sheet), 980 (pill). An inner radius equals the outer radius minus the padding.
- Shadows: `--shadow-1` for cards, `--sh-3` for sheets and drawers, `--sh-menu` (hairline plus a soft lift) for menus, `--thumb-sh` for raised thumbs. Cards have no borders.

## Materials
- `--mat-regular` (82%), used on the top bar and sub-nav; `--mat-thick` (94%), used on menus; `--mat-thin` (60%). Each is paired with `--blur` (20px) or `--blur-menu` (30px, saturate 180%).
- Materials sit on the controls layer only: the top bar, its sub-nav and menus. Sticky table headers, the detail section nav, the timeline year bar and the scrim are opaque or near-opaque, because content must never show through a sticky bar and a backdrop filter on a sticky layer flashes in Safari.

## Motion
- Durations 150/240/320/500 ms, easing `--ease-out` cubic-bezier(.25,.1,.25,1). `--ease-spring` (.32,.72,0,1) is used for sheets.
- View change: a 6px rise and fade (not on the map). Menus fade and scale in from 98%. Pressed buttons darken (`--fill-1`, or brightness .9 for filled buttons) instead of scaling.
- prefers-reduced-motion turns transitions into fades or removes them.

## Focus and accessibility
- Keyboard focus is a thin ring: `outline: var(--focus-w) solid var(--focus-c)`, 2px of the accent at 80%, offset `--focus-off` 2px. Text fields use a 1px offset. The ring follows the control's own radius and never changes the control's shape. Pointer clicks on selects and buttons show no ring (`:focus-visible`).
- Text contrast is at least 4.5:1, or 3:1 for large text and UI shapes, in both themes.
- Targets: `--ctl-h` 32 (regular), `--ctl-h-s` 28 (small), `--ctl-h-xs` 24 (mini, dense tables only) on desktop. With `(pointer: coarse)`, every button, field, pop-up and segment is at least `--tap` 44.

## Components
- **Top bar (toolbar):** frosted `--mat-regular`, `--hdr-h` 52, 0.5px separator. Wordmark on the leading edge, then the section links. Search, theme and help sit on the trailing edge. Section links are 13px regular in `--ink-2`, and the active one is `--ink` with a 2px rounded indicator (no weight change). Groups: Explore, Fighting, Armies, Order of battle, Navy, Browse, Insights, About. A one-item group (Order of battle, Navy, Browse, Insights, About) hides the sub-row. The bar fits on one row from 901px up. Spacing tightens at 1279, 1100 and 1060px instead of truncating labels. Below 901px a menu button replaces the links.
- **Sub-nav:** a 40px row inside the frosted bar, with a sliding 2px indicator and no weight change.
- **Menu sheet (≤900px):** an inset grouped list on the grouped background (#f2f2f7 / #1c1c1e), with white or #2c2c2e cells, a 44px row height and inset separators. The current item is in accent with a trailing checkmark. A header holds the title "Sections" and a circular close button. Esc, a tap on the scrim and the close button all dismiss it. Under 768px it is a bottom sheet with a grabber and 18px top corners. From 768 to 900px it is a side sheet.
- **Buttons:** a capsule `--ctl-h` high with 12px side padding. Secondary is the default: `--fill` with ink text. Primary (`.btn-primary`, Play, the home CTA) is the filled accent. Keep one or two prominent buttons per view. Plain (`.btn-quiet`) is transparent with a `--fill-4` hover. A toggle button (`aria-pressed=true`) gets `--tint-2` with accent text. Disabled is 40% opacity. Icon buttons are circles.
- **Search field:** a filled capsule with the magnifying glass inside on the leading edge, placeholder in `--ink-2` and a round clear button. In the top bar on phones it collapses to an icon and widens over the bar while in use.
- **Pop-up buttons (select):** a filled capsule with an up/down chevron (`--chev`) on the trailing edge. A filter's introductory label sits outside the button in secondary text with a colon ("Kind: [All fighting]"). An active filter is tinted (`--tint-2`, accent text).
  - The open menu uses `appearance: base-select` behind `@supports`, so browsers without it keep the native menu. It is a 12px-radius popover with 5px padding, a thick material, `--sh-menu`, a checkmark on the chosen option, and a 7px-radius accent highlight with white text for hover and keyboard focus. Only one highlight shows at a time: the pointer wins.
  - Menus are at least as wide as their button, at most 28rem wide and 62vh tall, and scroll inside. Optgroups get a secondary label and a separator. Keyboard: Enter, Space or the arrows open the menu, the arrows move, Enter chooses, Esc closes and type-ahead works. `change` fires as before.
- **Segmented controls** (`.seg`, `.seg-pill`, density):
  - A visible `--fill` track with 2px padding, sized to its content (`width: fit-content`), never stretched across the row and never faded at the edges.
  - The raised thumb is `--thumb` with `--thumb-sh`, concentric with the track: 8px inside the 10px `.seg`, or a pill inside `.seg-pill`.
  - Hairline dividers sit between unselected segments. Labels are 13px medium with no weight change on selection.
  - The track never clips the thumb (overflow visible). On phones `.seg` scrolls horizontally and uses a lighter thumb shadow.
  - Aim for no more than five to seven segments.
- **Toggles:** a 32×20 switch with a white knob and an accent fill when on (`.switch`, or the map legend's checkboxes). Plain checkboxes are for lists of options.
- **Chips:** 28px fill capsules (36px on touch). A selected chip is tinted. Badges and citations are fill pills with no borders. Union and Confederate chips are tinted.
- **Cards** (home cards, the "This week" panel, the legend, help, popovers): white, 18px radius, soft shadow.
- **Tables:** opaque sticky headers in 12px semibold grey, hairline rows, a hover fill. Pager and A–Z buttons are pills, and the current one is inverted.
- **Detail:** large bold title, fact tiles as grey 14px rounded tiles, segmented section tabs, circular timeline dots with a background halo, company chips as pills.
- **Drawer and sheets:** 18px radius, a deep shadow and a dimming scrim (no blur).
