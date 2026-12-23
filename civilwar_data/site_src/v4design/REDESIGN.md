# civilwar_v3 Redesign Spec

Audit screenshots: `/private/tmp/claude-501/s/106972701857/scratchpad/shots/rd-audit-{1440,1280,768,390}-{light,dark}-{tab|detail-*}.png` (52 files; harness `/private/tmp/claude-501/s/106972701857/scratchpad/rdaudit.mjs`, port 9487).

## 0. Audit findings (what is wrong today)

1. **Nav overflow and duplication.** At 1440 the 12 tab buttons plus search overflow: "Data & method" is clipped behind the search box. At 1280 and 768 the row scrolls sideways with no affordance. The `#tabs` NodeList holds a stray `Navy` button with no `data-v` (fleet.js injects it), so there are two "Navy" entries.
2. **Hero dominance.** On every non-map tab the navy-blue hero (kicker, 56px H1, paragraph, 5 stats) takes about 290px, so tables start below the fold. On the Map tab it collapses to a 40px bar. The two states look like two different sites.
3. **Two type systems clash.** Libre Franklin 800 (UI, H1, dates) sits next to Source Serif 4 (body, links). Table body is serif, headers are sans caps, and map labels are sans bold in 6 campaign colors. The mix has no rule behind it.
4. **Palette is modern-SaaS, not archival.** It uses pure white `#fff`, slate blue `#1d3557` and saturated reds and blues. Dark mode is navy-black (`#0d1320`), so it reads as a dashboard theme.
5. **Map chrome imbalance.** Four native selects of unequal width sit in a row ("All campaigns unde…" is truncated). "Follow a regiment" floats in the map corner. The right rail (This week) is a long unstyled list that runs below the fold. The legend and note sit below the histogram, about 900px down, where nobody sees them.
6. **Detail drawer.** It opens over a dimmed hero (the 1440 unit detail shows the hero behind it). Labels are sans caps, the chain-of-command gantt bars are too small (truncated "District of Vick…"), and the route map is a plain box. Each detail type (event, unit, person, campaign, vessel, cmd) uses its own section order.
7. **Tables.** Each tab hand-rolls its filters (search, 2 to 3 selects, a count). There is no sticky header, no sort affordance and no numeric alignment. Rows are tall and uneven on mobile (390 events: "Kind" column wraps, rows vary from 50 to 110px). There are no empty states.
8. **Mobile.** At 390 the header compresses to an H1 plus 3 stats, and the hamburger shows only the current tab name. Search is a 66px box with "Sear" cut off. Theme and help are icon squares of mismatched heights.

## 1. Information architecture

Five groups plus utility. The top bar shows groups. Each group opens a sub-tab strip (a second row, 40px, underline style) or, for single-item groups, goes straight to its page.

| Group | Sub-tabs (route key) | Old hashes mapped |
|---|---|---|
| **Explore** | Map (`map`), Timeline (`timeline`, new: histogram + This-week list full width) | `#map` |
| **Fighting** | Battles (`events`), Campaigns (`camps`), Raids & expeditions (`ops`), Movements (`moves`) | `#events #camps #ops #moves` |
| **Armies** | Regiments (`units`), Order of battle (`oob`), Commands (`cmds`), Commanders (`people`) | `#units #oob #cmds #people` |
| **Navy** | Navy (`navy`) with fleet.js segmented sub-views kept inside the page | `#navy` |
| **Insights** | Statistics (`stats`) | `#stats` |
| **About** | Data & method (`data`) | `#data` |
| utility | Search (⌘K / `/`), theme toggle, help | none |

Home lives at `#` / `#home`.

**Routing rules.**
- Route keys stay the same, so every existing `#events`, `#unit/U…`, `#campaign/…?tab=camps` and `#map?date=…&zoom=…` keeps working.
- `nav.js` holds `GROUPS = [{id,label,items:[{v,label}]}]` and derives the active group from `CURTAB`.
- A bare `#` with no stored state shows Home. A returning visitor (localStorage `cw.seenHome`) lands on Map, which keeps today's behaviour for deep links.
- Add aliases `#battles→events`, `#regiments→units`, `#raids→ops`, `#about→data`, `#timeline`. Register them with `CW.route.on`. They redirect with `replace:true`.
- The detail `?tab=` param still names the underlying list tab. The group is derived from it.

## 2. Home / landing state

A single screen at 1440, with no scrolling needed for the core:
- **Masthead.** Kicker "A Compendium of the War of the Rebellion · Dyer, 1908", display serif H1 "Every Union regiment, every fight", one-sentence lede (≤ 160 chars) and a primary button "Open the map" (to `#map?date=1861-04-12` with autoplay off). Below that sits a large inline search field ("Find a regiment, battle, commander…").
- **Stat strip.** A ruled row of 5 figures in oldstyle numerals: regiments, engagements, campaigns, expeditions, commands.
- **Three entry rows (cards, 3 to 4 per row):**
  1. *On this day*: engagements whose month and day match today, with year chips. Each links to `#map?date=` and to the event.
  2. *Featured campaigns*: Gettysburg, Vicksburg, Atlanta, Overland and Peninsula. Each card shows a mini route thumbnail (reuse the detail mini-map renderer), dates and a "Play campaign" link (`#map?campaign=…`).
  3. *Famous regiments*: 20th Maine, 54th Massachusetts, 1st Minnesota, Iron Brigade units and the 5th NY Zouaves. Each card shows losses and the number of engagements and links to `#unit/…`.
- **Footer band** with "How this was built" linking to `#data`.

Data comes from the existing `CW.data` and needs no new fetch. Curated IDs are resolved by name lookup at runtime through `CW.search`.

The old hero header is **removed** from all list tabs. Its stats move to Home only. Every tab gets the same 56px top bar.

## 3. Design system ("Archival")

### Type
- Display: **"Libre Caslon Display"** (or "Playfair Display" as a fallback), used only for H1, the detail-page hero title and the Home masthead.
- Text: **Source Serif 4**. Keep it, and turn on `font-variant-numeric: oldstyle-nums` in prose and `tabular-nums lining-nums` in tables.
- UI: **Libre Franklin** at 500 and 600 only. Drop weight 800. It covers controls, table headers, labels and chips.
- Mono (citations, IDs): ui-monospace.
- Scale (1.2 ratio, rem): `--fs-xs .75`, `--fs-s .8125`, `--fs-m .9375`, `--fs-base 1`, `--fs-l 1.2`, `--fs-xl 1.44`, `--fs-2xl 1.728`, `--fs-3xl 2.488` (display only). Line heights: prose 1.55, UI 1.3, display 1.1.
- Labels: small caps (`font-variant-caps: all-small-caps; letter-spacing:.04em`) instead of uppercase with letter-spacing.

### Color roles (`light-dark()` pairs)
| Role | Light | Dark |
|---|---|---|
| `--paper` (page) | #f6f1e7 | #17140f |
| `--paper-2` (card/raised) | #fbf8f1 | #201c16 |
| `--paper-3` (sunken/inputs) | #efe8da | #120f0b |
| `--ink` | #23201b | #ece4d4 |
| `--ink-2` (secondary) | #5c554a | #b3a993 |
| `--ink-3` (tertiary/disabled) | #8a8274 | #7d7464 |
| `--rule` | #d9cfbd | #3a342a |
| `--rule-strong` | #b8ab94 | #574e40 |
| `--accent` (links, focus, Union) | #2c4a6e (Union blue, ink-faded) | #8fb0d8 |
| `--accent-2` (selection bg) | #dfe6ee | #26313f |
| `--confed` | #7a6a55 (butternut-grey) | #c2ad8c |
| `--blood` (battles/losses) | #9b2226 | #e0676a |
| `--ochre` (skirmish) | #b5762a | #e0a55a |
| `--slate` (expeditions) | #5f6f73 | #9fb0b3 |
| `--verdigris` (navy/water) | #3f6f6a | #7fb3ac |
| `--hl` (search highlight) | #f3dc8a | #6b5a1e |

- Map land uses `--paper-3`, water `#dfe3df` / `#1c2226`, borders `--rule`.
- Campaign colours: one 8-step categorical set derived from the roles above (blood, accent, verdigris, ochre, plum #6d4c6e, olive #6b6b2e, slate, sienna #8a4b2f). Each pair is validated for ≥ 3:1 against paper in both modes.
- **Keep old variable names as aliases** (`--bg: var(--paper)`, `--card: var(--paper-2)`, `--line: var(--rule)`, `--red: var(--blood)`, `--blue: var(--accent)`, `--u`, `--c`, `--sk`, `--ex`, `--inc`, `--mute: var(--ink-2)`, `--hdr-bg: var(--paper)`) so the modules don't break. The top bar becomes paper with an ink rule underneath, not navy.

### Spacing, radius, elevation
- Space: 4-pt scale `--sp-1 4px … --sp-8 48px` (4, 8, 12, 16, 24, 32, 40, 48).
- Radius: `--r-xs 2px`, `--r-sm 4px`, `--r-md 6px`, pill 999. Archival means small radii; nothing above 8px except sheets (12px top corners on mobile).
- Elevation: there are no drop shadows on cards. Cards use a 1px `--rule` border. Floating layers (popovers, drawer, tooltip, follow panel) use `--shadow-1: 0 1px 2px rgb(35 32 27/.08), 0 4px 16px rgb(35 32 27/.10)`. Dark mode uses black at .4 opacity plus a 1px `--rule-strong` border.
- Hairline double rule (`border-top:3px double var(--rule-strong)`) is the signature divider for section heads and the stat strip.

### Components (each gets one class family in `ui.css`)
- **Button** `.btn`: 32px tall (28px for `.btn-s`). Variants are default (paper-2, rule border), primary (ink bg, paper text), quiet (no border) and icon (square). Focus is a 2px `--accent` outline with 2px offset.
- **Select / input**: same height as buttons. Custom chevron via background SVG. `max-width` plus ellipsis. Placeholder colour `--ink-3`.
- **Chip** `.chip`: 24px, pill, rule border. `.chip[aria-pressed=true]` fills with accent-2. Removable chips show a × button.
- **Badge** `.badge`: small caps, 20px, no fill, a coloured 6px dot plus a label (battle, skirmish, expedition…). This replaces the filled uppercase pills.
- **Citation chip** `.cite-chip`: mono `--fs-xs`, `[Dyer p. 1234]`, dotted underline, hover tooltip with the full source and a copy button.
- **Tabs / sub-tabs** `.seg`: underline style, a 2px ink indicator that animates with `transform`. Used for sub-nav, detail section nav and the fleet views.
- **Card** `.card`: paper-2, 1px rule, 16px padding, title in UI 600 and meta in ink-2.
- **Drawer / sheet** `.sheet`: right side, 560px at ≥1024 (it becomes a full detail page, see §5). On mobile it is a bottom sheet with a grab handle, snapping at 50% and 92%.
- **Tooltip** `.tip`: ink background, paper text, `--fs-s`, 6px radius, 120ms fade.
- **Key/value** `.kv`: small-caps labels in ink-2, values in serif.
- **Stat** `.stat`: oldstyle numeral in display font, small-caps label.
- **Empty state** `.empty`: centred, a short serif line plus a "Clear filters" button.

### Motion
- Tokens stay (`--dur-1 120ms`, `--dur-2 180ms`, `--dur-3 260ms`, `--dur-4 400ms`, `--ease-out cubic-bezier(.2,.7,.2,1)`). Animate only opacity and transform.
- Drawer: 260ms slide plus fade. Tab indicator: 180ms. Hover: 120ms.
- `prefers-reduced-motion` turns transitions off.
- Never animate layout during map playback (60 fps rule).

### Iconography
- One inline SVG sprite (`#i-play`, `pause`, `search`, `close`, `follow`, `link`, `sun`, `moon`, `help`, `chevron`, `filter`, `map`, `calendar`, `anchor`, `flag`, `sword`), 1.5px stroke, 16 and 20 px sizes, `currentColor`.
- Replace the emoji and text glyphs (☾, ?, ×, ✛) with these icons.

## 4. Tables: one shared component (`modules/table.js` + `table.css`)

API: `CW.table.mount(el, {columns:[{key,label,align:'num'|'text'|'date',sort:fn|true,width,render}], rows|fetch, filters:[{key,label,type:'search'|'select'|'chips',options}], defaultSort, density:'comfortable'|'compact', rowHref:r=>hash, empty:'…', id})`.

- Sticky header (top = top bar + sub-tab height via `--sticky-top`).
- Sort: click the header to cycle asc → desc → none. Shows an arrow icon and sets `aria-sort`. Shift-click for a secondary sort. The sort is persisted in the URL query (`?sort=-losses`).
- Filter bar: a search field plus selects collapsed into **filter chips**, using a "Filters" popover on ≤768. There is a result count ("10,326 battles · 3 filters · Clear") and the filter state lives in the hash query.
- Density toggle (comfortable 44px / compact 32px rows), saved in localStorage.
- Numeric columns are right-aligned with `tabular-nums lining-nums`. Dates use a fixed-width format "Jul 1–3, 1863".
- Row hover uses `--paper-3`. The whole row is clickable (one `<a>` stretched over the row), with keyboard ↑↓ and Enter.
- Virtual scroll for more than 500 rows (fixed row height per density, about 30 rows overscan). Below 500 rows, render everything.
- Mobile (<640): rows become 2-line list items (primary column bold on line 1, secondary columns as a meta line on line 2). Column priorities are set with `priority:1..3`.
- Empty state, loading skeleton (5 shimmer rows; the shimmer is turned off under reduced motion).
- Tabs that move to it: events, camps, ops, moves, units, cmds, people, navy lists (vessel lists inside fleet.js call `CW.table`), and the stats tables.

## 5. Detail pages family

A single layout, `detailShell({type, title, subtitle, badges, facts, actions, sections})`:
- **Presentation.** At ≥1024 the detail opens as a **wide panel** (min(880px, 62vw)) on the right, over the *list* (the list stays visible but dimmed). The hero header is gone, so nothing large shows behind it. Below 1024 it is a full-screen page with a back button. URL routes are unchanged.
- **Hero**: type kicker (small caps, coloured dot), display-serif title, subtitle (state · arm · dates), badges, actions (Follow on map, Show on map at date, Copy link, Cite).
- **Fact strip**: 3 to 6 stat cells (for example, unit: organized, mustered out, engagements, deaths; event: dates, place, Union losses, units engaged; campaign: dates, days, engagements, losses; person: rank, commands held, years; formation: parent, children count, period; vessel: class, tonnage, guns, squadron).
- **Section nav**: a sticky `.seg` inside the panel (Overview · Timeline · Map · Command · Units · Sources). Only sections that have data appear. Scroll-spy highlights the current one.
- **Canonical section order** for all types: Overview (kv) → Timeline (service/events list on a vertical rule with date gutter) → Map (mini-map with paper styling, route in accent, events in blood, a "Open on main map" link) → Command / Hierarchy (chain.js gantt with bars ≥ 20px, labels inside or beside, tooltip with the full name) → Related (units, sub-formations, ships) using the shared table in compact density → Sources (citation chips).
- Every type implements a `facts()` and `sections()` provider: detail.js (event, unit, loc, campaign, person, cmd), chain.js (command section), oob.js (formation page, cmd), fleet.js (vessel, naval).

## 6. Map chrome: **owned by D** (it shares the mini-map, follow and card renderers with the detail pages)

Layout at ≥1280: the map column is flexible and the right rail is 340px.
- **Top control bar** above the map, one row: date display (display serif, 28px, with a calendar button that opens a native `input[type=date]` limited to 1861-04-12 to 1865-06-30), transport (◀ week, Play/Pause icon button, week ▶), speed as a segmented control (1d · 3d · 1w · 1m), then a right-aligned "Region ▾", "State ▾" and "Campaign ▾" set as equal-width (160px) custom selects with ellipsis.
- **Map overlays**: top-left Follow pill (search icon plus "Follow a regiment", 240px) that expands into the follow panel as a floating card. Top-right zoom/region quick buttons. Bottom-left **collapsible legend card** (event types with checkboxes, unit glyphs, major ring, campaign areas toggle). It moves *onto* the map from below the fold.
- **Timeline** (histogram) docked directly under the map, 72px, full width of the map column, with year labels in small caps, a playhead in ink and a hover tooltip showing the week and count. The note text goes into the legend card's "?" tip.
- **Right rail, "This week" card**: a paper-2 card with a double-rule top. Shows the week range, a summary line, top 5 engagements (with blood dots sized by losses) and a "Campaigns active" list collapsed to 5 with "+N more". The rail scrolls independently, with a height equal to the map plus timeline.
- Map labels: battle labels in UI 600 with a paper halo, campaign labels in small-caps serif in their category colour, with a maximum of 8 visible (collision-culled).
- At 768 to 1279 the rail drops below the map as a 2-column card row. At <768, see §7.

## 7. Mobile (≤767)

- Top bar 52px: wordmark (short "Dyer's Compendium"), search icon (opens a full-screen search sheet), theme, menu.
- The menu opens a full-height sheet listing the groups and their items (a grouped list, current item marked).
- Group sub-tabs are a horizontally scrollable `.seg` with edge fade masks.
- Map: full-bleed map (60vh) with a compact control bar (date, play, a calendar button and a "Filters" button that opens a sheet holding region, state, campaign, speed and legend). Histogram 56px. The This-week card becomes a bottom sheet peeking at 96px.
- Tables use the 2-line list rows. Filters go in a sheet.
- Details are full screen, with a sticky compact header (back, title truncated, share) and the section nav as a scrollable `.seg`.
- Touch targets ≥ 44px. Safe-area insets respected.

## 8. Ownership areas and checklists

Shared contract: all areas use only the tokens and classes defined by A. B owns the DOM skeleton IDs. C and D register through `CW.table` and `detailShell`. Nobody edits another area's files. Run `make.sh` and both QA harnesses before handing off. Playback must stay at 60 fps (`apiwork/bench.mjs`).

### A. Tokens and design-system CSS: `head.html` (`:root` tokens, base element styles), new `modules/ui.css`, `modules/polish.css`
- [ ] Load the fonts (Libre Caslon Display 400; Source Serif 4 400/600 with italics; Libre Franklin 500/600) with `font-display:swap` and preconnect. Subset where possible.
- [ ] Define every token in §3 (type scale, colour roles light/dark, space, radius, shadow, motion), plus the aliases for all old names (`--bg --card --line --mute --red --blue --blue2 --u --c --sk --ex --inc --hl --hover --selected --hdr-bg --hdr-ink --land --cat1..8 --ctl-*`).
- [ ] Base styles: body on paper, serif text, oldstyle numerals in prose, `h1–h3` scale, links in accent with an underline on hover only, `::selection` in accent-2, and focus-visible rings.
- [ ] `ui.css`: `.btn` (+ `-primary -quiet -icon -s`), select/input skin, `.chip`, `.badge` (dot variant per category), `.cite-chip`, `.seg` (animated indicator), `.card`, `.sheet` (side and bottom variants), `.tip`, `.kv`, `.stat`, `.empty`, `.skeleton`, the `.rule-double` divider.
- [ ] Inline SVG icon sprite in `head.html` (or `body.html` top, coordinated with B) with the icon list in §3.
- [ ] Dark mode: verify contrast ≥ 4.5:1 for text and ≥ 3:1 for UI and map categories. Map canvas colours read from CSS vars (`getComputedStyle`) through the existing `CW.theme` change event.
- [ ] Delete superseded rules in `polish.css` and fix the specificity fights. Run a CSS size check (no growth above +15 KB gz).
- [ ] `prefers-reduced-motion` block.

### B. Navigation, IA, Home and routing: `app.js` (nav/tab code and router only), `body.html`, new `modules/nav.js` + `nav.css`, `modules/search.js`/`search.css` (header placement only)
- [ ] Replace the hero header and the flat `#tabs` with a 56px top bar: wordmark, group nav, search trigger (⌘K and `/`), theme and help icons. Remove the stray injected Navy button: fleet.js must stop injecting it (coordinate with D through the slot API). B renders Navy from `GROUPS`.
- [ ] `nav.js`: the `GROUPS` config from §1, a group bar, a sub-tab `.seg` row (hidden for single-item groups), active state derived from `CURTAB`, keyboard nav (arrow keys within the group, `g` then a letter shortcut optional).
- [ ] Router: aliases (`battles regiments raids about timeline home`), redirects with `replace:true`, and `#`/`#home` showing Home. A regression test covers every old hash in the QA harness (`#map?date=…&zoom=…`, `#events`, `#unit/ID?tab=units`, `#campaign/ID?tab=camps`, `#vessel/0?tab=navy`, `#oob`, `#stats`, `#data`).
- [ ] Home view `#v-home` (§2): masthead, inline search, stat strip, On this day, Featured campaigns, Famous regiments, footer. Mini-route thumbnails come from D's `CW.detail.miniMap` (ask D for that export); a static fallback is acceptable if it isn't available.
- [ ] Timeline view `#v-timeline`: full-width histogram plus a chronological, week-by-week list (reuse the maptime.js data).
- [ ] Mobile header and menu sheet (§7). The search sheet is full screen.
- [ ] Stats move from the header into Home. Remove `#stats` from the header (keep the element ID only if modules query it; check with grep).
- [ ] Page `<title>` updates per route.

### C. Shared table component and every table tab: new `modules/table.js` + `table.css`, the list-rendering parts of `app.js` for events/camps/ops/moves/units/cmds/people, `modules/stats.js`/`stats.css` tables
- [ ] Implement `CW.table.mount` per §4 (sticky header, sort with `aria-sort` and URL persistence, filter chips and popover, count with Clear, density toggle, numeric alignment, whole-row links, keyboard nav, empty state, skeleton, virtual scroll for more than 500 rows, mobile 2-line rows with column priorities).
- [ ] Migrate the Battles, Campaigns, Raids & expeditions, Movements, Regiments, Commands and Commanders tabs. Remove the bespoke filter rows.
- [ ] Move the per-tab intro paragraphs into a one-line `.meta` description above the table.
- [ ] Column specs: Battles (Dates, Engagement, Kind badge, State, Union losses num, Units num). Campaigns (Dates, Campaign, Theatre, Days num, Engagements num, Losses num). Regiments (Unit, State, Arm badge, Organized date, Mustered out date, Engagements num, Deaths num). Commanders (Name, Highest command, Commands num, Years). Commands (Formation, Level, Parent, Period, Units num).
- [ ] Expose `CW.table` for D (compact density inside detail Related sections) and for fleet.js lists.
- [ ] Performance: sorting 10k rows takes ≤ 50 ms and scrolling holds 60 fps at 1440 and 390 (bench). No layout thrash on filter typing (debounce 120 ms).
- [ ] Stats tab: tables use the component. Charts use the token colours (consult the dataviz palette rules).

### D. Detail pages family and map chrome: `modules/detail.js`/`.css`, `chain.js`/`.css`, `oob.js`/`.css` (formation page), `fleet.js`/`.css` (vessel page and Navy tab body), `follow.js`/`.css`, `maptime.js`/`.css`, the map section of `body.html` (`#v-map` inner markup only, coordinated with B), and the map-drawing parts of `app.js`
- [ ] `detailShell` per §5: wide panel at ≥1024 over a dimmed list, full-screen page below 1024, hero, fact strip, sticky section nav with scroll-spy, canonical section order, Sources as citation chips.
- [ ] Provide `facts()`/`sections()` for event, unit, loc, campaign, person, cmd (detail.js), formation (oob.js) and vessel/naval (fleet.js). They must look identical structurally.
- [ ] chain.js: gantt bars ≥ 20px, readable labels with ellipsis and tooltip, year axis in small caps, paper styling, current-date marker when opened from the map.
- [ ] Mini-map restyle (paper land, accent route, blood events). Export `CW.detail.miniMap(el, opts)` for B's Home cards.
- [ ] fleet.js: stop injecting a Navy tab button. Render the segmented views with `.seg`. Vessel lists through `CW.table`.
- [ ] Map chrome per §6: top control bar (date with calendar picker, transport, speed segmented control, equal-width filter selects), on-map Follow pill and panel, collapsible on-map legend card, docked 72px histogram with hover tooltip, right-rail This-week card with collapse-to-5, label styling and culling (max 8 campaign labels).
- [ ] Responsive map: rail below the map at 768 to 1279, and the mobile layout per §7 (filters sheet, This-week bottom sheet).
- [ ] The 60 fps playback check with `apiwork/bench.mjs` must pass after the restyle: no CSS var reads per frame (cache colours on theme change), and overlays use `transform` only.

## 9. Acceptance

- Screenshots regenerated with `rdaudit.mjs` at 1440, 1280, 768 and 390 in light and dark for every tab and every detail type. Nothing is clipped, no nav overflows, and nothing is duplicated.
- The `qa.mjs full` and `r2final.mjs` harnesses show zero console errors. All old hashes resolve.
- Lighthouse a11y ≥ 95. Contrast checks pass in both themes.
- Playback holds 60 fps.
