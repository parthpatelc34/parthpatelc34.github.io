# civilwar_v3 extension API (`window.CW`)

The page is split so that features can live in their own files:

| File | What it is |
|---|---|
| `build/head.html` | `<head>`, all CSS. Colors are CSS variables on `:root`. |
| `build/body.html` | Markup only, plus `<script src="app.js">` and `CW.loadModules(...)`. **Feature modules do not edit it.** |
| `build/app.js` | The app (map, tables, detail drawer) and the `window.CW` API at the end. |
| `build/modules/manifest.json` | Ordered list of module files to load. |
| `build/modules/*.js, *.css` | Feature modules. |
| `build/make.sh` | Assembles `build/index.html` and copies it, `app.js` and `modules/` to `dev/` (`--site` also to `site/civilwar_v3/`). |

## Rules for modules

- One module = one `modules/<name>.js` (and optionally `modules/<name>.css`). Add both to `manifest.json` (CSS first). Files load **in list order** (scripts with `async=false`).
- Wrap the module in an IIFE; touch the app only through `CW`. App internals (`S`, `D`, `draw`, ...) are globals but are not a stable API.
- Module scripts run after `app.js`, usually **before the data has loaded**. Do data-dependent work in `CW.onReady(fn)` or a `registerTab` render function. The first URL is applied after all modules have loaded (or after 4 s), so routes and tabs registered at the top level of a module are seen by the first navigation.
- Map layers run in the 60 fps playback loop: do no allocation-heavy work, DOM access or `fetch` in a draw function. Cache projected points per view (key them by `tf.k`, `tf.x0`, `tf.y0`).
- Every fact shown must carry its Dyer page citation. Use `CW.util.cite(src)` on the `src` field of shard records, or `pr`, `src` and similar fields.
- Use the CSS variables (`var(--ink)` etc.) and `tf.colors` on the canvas, never literal colors, so both themes work.
- After editing, run `build/make.sh` (dev) and test at http://localhost:8773/.

```json
{ "version": "3", "modules": ["labels.css", "labels.js", "datejump.js"] }
```
Change `version` to bust caches: it is added as `?v=` to every module URL.

```js
// modules/hello.js
(() => {
  CW.onReady(cw => {
    cw.ui.add('side-top', '<div class="panel"><h3>Hello</h3><p id="hello-n"></p></div>');
    cw.map.onDateChange(iso => { document.getElementById('hello-n').textContent = iso; });
  });
})();
```

---

## Lifecycle

| Member | Description |
|---|---|
| `CW.version` | `'1.0.0'` |
| `CW.ready` | Promise resolving with `CW` once core data is loaded, modules are loaded and the first URL has been applied. |
| `CW.onReady(fn)` | `fn(CW)` once ready (runs right away, in a microtask, if already ready). |
| `CW.isReady` | Boolean. |
| `CW.loadModules(url)` | Used by `index.html`: loads the manifest's files in order. Resolves when all scripts have loaded. A module that fails to load is logged and skipped. |

## Event bus

```js
const off = CW.on('date', (iso, info) => {...});  // returns an unsubscribe function
CW.once('ready', cw => {...});
CW.off('date', fn);
CW.emit('mymodule:thing', payload);               // modules may emit their own events (prefix them)
```
A handler that throws is logged and does not stop the other handlers.

Built-in events:

| Event | Arguments | When |
|---|---|---|
| `ready` | `CW` | Once, at start-up. |
| `date` | `iso` (`'1863-07-01'`), `{t, playing}` | The map's calendar day changes (also during playback, once per day). |
| `play` | `true` / `false` | Playback starts or stops. |
| `tab` | `id, previousId` | A tab is shown. |
| `route` | `CW.route.current()` | After a URL has been applied (load, back/forward, `route.go`). |
| `detail` | `{type, id}` | A record opens in the drawer (`type`: `unit`, `campaign`, `loc`, `cmd`, `person`, `vessel`, `naval`, `event` off the map, or a registered type). |
| `detailclose` | `'drawer'` or `'event'` | The drawer or the map's event panel closes. |
| `pick` | `{type:'event', id}` | An engagement is selected on the map (side panel). |
| `campaign` | `{id, index}` | A campaign is shown on the map. |
| `theme` | `'auto'`, `'light'` or `'dark'` | The theme changes. |
| `orgs` | `ORG` | `orgs.json` (commands, commanders) has loaded. |

## Data: `CW.data`

Core data (`core.json`, `tracks.json`) is loaded before `ready`. Records are compact arrays; the accessors return decoded objects.

| Member | Returns |
|---|---|
| `core` | The raw `core.json` object (`events, units, locs, camps, parts, vessels, naval, stats`, plus index maps `byEv, byUn, byLoc`, `unitEv`, `locEv`, `tracks`). |
| `events() units() locs() camps() vessels() naval() parts() tracks() stats()` | The raw arrays. |
| `eventIndex(id) unitIndex(id) locIndex(id) campaignIndex(id)` | Array index for an id, or `undefined`. |
| `event(idOrIndex)` | `{id, index, name, type, start, end, state, locs, killed, wounded, missing, unionLoss, opposingLoss, records, campaignName, cls, campaign, campaignId, units, lat, lon, major, group}` or `null`. `cls`: 0 combat, 1 expedition/operation, 2 troop movement, 3 campaign record, 4 administrative. `campaign` is an index into `camps()` or -1. `units` are unit ids. `lat/lon` are the map position (null if not on the map). `major` is the map's ring: 15+ merged records or 500+ Union losses. `group`: 0 battle, 1 skirmish, 2 expedition, 3 movement. |
| `unit(idOrIndex)` | `{id, index, name, state, arm, echelon, organized, musteredOut, deaths, events, hasTrack}`. |
| `loc(idOrIndex)` | `{id, index, name, state, lat, lon, events}`. |
| `campaign(idOrIndex)` | `{id, index, name, theater, kind, start, end, states[], parent, events (ids), eventCount, engagements, units}`. |
| `eventDetail(id)` | Promise of the event's shard record (`d/e_XX.json`): `sm` summary, `r` result, `nv` other names, `pr` parts/pages, `uc`/`oc` commanders, `lr` loss remarks, `ou` opposing units, `uu` troops as listed, `src` citation. |
| `unitDetail(id)` | Promise of the unit's shard record (`d/u_XX.json`): `at` attachments `[from, to, command, part, note]`, `sv` service `[from, to, text, eventIndex, ..., ..., note]`, `ls` losses, `src` citation, and organization fields (`op, od, mi, mo, mop, tm, f, nk, v, dc, cw, lo`). |
| `shard(kind, id)` | Promise of the whole shard file (`kind` `'e'` or `'u'`). Cached; each file is fetched once. |
| `orgs()` | Promise of `orgs.json`: `{cmd: {id: {n, t, p, cr, dc, b, src, cc:[[name, rank, from, to]], tr}}, persons: [[name, ranks, fate, src]]}`. Loaded on demand. |
| `orgsLoaded()` | `orgs.json` if already loaded, else `null`. |
| `person(id)` | `{id:'P12', name, ranks, fate, src}` (needs `orgs()` first). Person ids are `P` + index. |
| `command(id)` | Command record (needs `orgs()` first). |
| `states()` / `net()` | Promises of `states.json` (TopoJSON) / `net.json` (rails, rivers, graph). |
| `mapEvents()` | The map's engagement list, sorted by start: `{i (event index), e (raw record), s, end (day numbers), lat, lon, g (group), key (major), loss, size}`. |
| `movers()` | Unit tracks on the map: `{u (unit index), name, arm ('inf'/'cav'/'art'), s (stations [arrive, leave, lat, lon, guessed, , locIndex, projected])}`. |
| `unitPositionAt(unitId, iso)` | `{lat, lon, certain, opacity}` or `null`. |

Raw record layouts (for speed in hot loops): event `[id, name, type, start, end, state, locIds, killed, wounded, missing, unionLoss, opposingLoss, records, campaignName, cls, campaignIndex]`; unit `[name, state, arm, echelon, organized, musteredOut, deaths, id]`; loc `[name, state, lat, lon, id]`; campaign `[id, name, theater, kind, start, end, 'VA;MD', parentId, nEvents, nEngagements, nUnits, eventIndexes]`.

```js
CW.onReady(async cw => {
  const g = cw.data.event('E78bf937740');            // Gettysburg
  const x = await cw.data.eventDetail(g.id);
  el.innerHTML = `${cw.util.esc(g.name)}: ${g.unionLoss} Union losses ${cw.util.cite(x.src)}`;
});
```

## Utilities: `CW.util`

| Member | Description |
|---|---|
| `esc(s)` | HTML-escape. |
| `fmt(iso)` / `range(a, b)` | `'Jul 1, 1863'`; `'Jul 1, 1863 – Jul 3, 1863'` (handles `YYYY` and `YYYY-MM`). |
| `cite(src)` | Dyer citation HTML from a `src` string like `'2:20,550;3:2033'` → "Dyer Pt. II, PDF p. 20, 550 · Pt. III, PDF p. 2033". |
| `link(type, id, label)` | HTML `<a>` that opens a record (`CW.openDetail`). |
| `d2t(iso)` / `t2iso(t)` | ISO date ↔ map day number (days since 1860-11-01; `YYYY-MM` means the 15th). |
| `dateLabel(t)` / `dateShort(t)` | `'July 1, 1863'` / `'Jul 1, 1863'`. |
| `states` | Map of state codes to names. |
| `unionLoss(rawEvent)` | Union losses of a raw event record. |
| `distanceMiles([lat,lon], [lat,lon])` | Great-circle miles. |
| `$(selector)` | `document.querySelector`. |

## Router: `CW.route`

The URL hash is `#<path>?<query>`. Every navigation is bookmarkable.

| Path | Shows |
|---|---|
| `#map`, `#events`, `#camps`, `#ops`, `#moves`, `#units`, `#cmds`, `#people`, `#navy`, `#data` | A tab. Registered tabs add their own id (e.g. `#stats`). |
| `#unit/<id>`, `#campaign/<id>`, `#person/<id>`, `#loc/<id>`, `#cmd/<id>`, `#vessel/<n>`, `#naval/<n>` | A record in the drawer, over the tab named by `tab=` (or the current tab; the map on first load). |
| `#event/<id>` | On the map: selects the engagement in the side panel and moves to its date. With `tab=<other>`: in the drawer. |
| Any other path | Handled by `CW.route.on` handlers; if none match, the map is shown. |

Query parameters (global ones stay across tabs):

| Param | Meaning |
|---|---|
| `date=1863-07-01` | Map date (also accepts `YYYY-MM`). Old `t=` is read too. |
| `view=lon,lat,k` | Map centre and zoom factor (k=1 is the whole country). Written whenever the view is not a preset. |
| `zoom=va` | A preset area from the map's area menu (`va, shen, tn, msv, ga, trans, gulf, west`). |
| `camp=<campaignId>` | Campaign filter on the map (fits the view to it if no `view`/`zoom`). |
| `follow=<unitId>` | Followed regiment. |
| `chap=VA` | State filter. |
| `f=1110` | Event-class checkboxes: battles, skirmishes, expeditions, movements. |
| `g=11100` | Layers: campaign areas, regiments, railroads/rivers, rail routing, fade guessed. |
| `speed=7` | Playback days per second. |
| `focus=...` | Applied on load: `event/<id>`, `unit/<id>`, `campaign/<id>`, a bare id, or `lon,lat[,k]`. See `CW.map.focus`. |
| `tab=units` | Tab under a detail path. |
| `q=maine`, `q-<table>=...`, `<selectId>=...` | Table-tab filters: the tab's search box and its selects (e.g. `#units?q=maine&ust=ME`). Dropped when switching tabs. |

Defaults are omitted. The map state is written to the URL 250 ms after it settles (never during playback) with `replaceState`; opening a record or changing tabs adds a history entry, so Back closes the record or returns to the tab. Legacy links (`#tab=map&t=1862-12-13&unit=U…`) are converted.

| Member | Description |
|---|---|
| `go(target, {replace})` | Navigate. `target` is a string (`'unit/U123'`, `'#map?date=1863-07-01&focus=event/E1'`) or `{path, params}` (params merged into the current query; `null` deletes). A string without `?` keeps the current global params (date, view, filters). Adds a history entry unless `replace`. |
| `on(pattern, handler)` | `pattern`: `'stats'`, `'compare/:a/:b'`, `'tour/*'` or a RegExp (named groups become params). `handler(params, query: URLSearchParams, current)` runs whenever a matching URL is applied, after the built-in handling, and right away if the current URL already matches. Returns an unsubscribe function. |
| `current()` | `{path, hash, query, params (object), tab, detail: {type, id} or null}`. |
| `set(params, {push})` | Merge params into the URL without navigating (`null`/`''` deletes). Use for a module's own state. |
| `addGlobal(key)` | Keep a module param across tab switches (otherwise non-global params are dropped when the tab changes). |
| `get(key)` | One query param. |
| `href(path, params)` | Build a hash string for links: `<a href="${CW.route.href('map',{date:'1863-07-01'})}">`. |
| `parse(hash)` | `{path, params}`. |

```js
CW.route.go('unit/Ued6ec04f99');
CW.route.go('#map?date=1863-07-01&focus=event/E78bf937740');
CW.route.go({ params: { date: '1864-05-05' } });
CW.route.on('compare/:a/:b', ({ a, b }) => showCompare(a, b));
```

## Records: `CW.openDetail(type, id)`

Opens a record in the drawer (or, for `event` while the map is shown, in the map's side panel) and updates the URL. Types: `event`, `unit`, `campaign` (alias `camp`), `loc`, `person` (`P<index>`), `cmd`, `vessel` (index), `naval` (index), or any registered type.

| Member | Description |
|---|---|
| `CW.openDetail(type, id)` | Open a record. |
| `CW.closeDetail()` | Close the drawer and the map's event panel. |
| `CW.registerDetail(type, render)` | New record type: `render(boxElement, id)` fills the drawer. It also becomes routable as `#<type>/<id>`. |

```js
CW.registerDetail('battlefield', (box, id) => { box.innerHTML = `<h2>${CW.util.esc(id)}</h2>`; });
CW.openDetail('battlefield', 'antietam');   // URL: #battlefield/antietam
```

## Tabs: `CW.registerTab(id, label, render, opts)`

Adds a tab button and an empty `<section class="view" id="v-<id>">`. `render(section, CW)` runs once, the first time the tab is shown (always after data has loaded). Options: `before: 'data'` (insert before that tab's button; default: last), `onShow(section, CW)` (every time it is shown). Returns the section. The tab is routable as `#<id>`; if the URL already names it when it registers, it is shown.

```js
CW.registerTab('stats', 'Statistics', (el, cw) => {
  el.innerHTML = `<h2>Statistics</h2><p>${cw.data.units().length} units</p>`;
}, { before: 'data' });
```

`CW.showTab(id)`, `CW.currentTab()`.

## UI slots: `CW.ui`

Empty containers in the markup (hidden while empty):

| Slot | Where |
|---|---|
| `header` | In the page header, under the stats. |
| `tabs-end` | Right end of the tab bar (flex row). |
| `map-controls` | In the map's control row, after the selects (`display:contents`, so children sit in the row). |
| `map-overlay` | Absolutely positioned over the map (`inset:0`, `pointer-events:none`; its children get `pointer-events:auto`). Position children yourself. |
| `map-below` | Under the map legend and layer checkboxes. |
| `side-top` / `side-bottom` | Map side column, above the event panel / below "Fighting this week". Use `<div class="panel"><h3>…</h3>…</div>` to match. |
| `drawer-top` | Top of the record drawer, above the record. |
| `footer` | Start of the footer. |

| Member | Description |
|---|---|
| `slot(name)` | The slot element. |
| `slots()` | Slot names. |
| `add(name, htmlOrElement, {order, id, tag})` | Append (sorted by `order`, default 0). Returns the element. |
| `remove(el)` | Remove it. |
| `drawer.open(htmlOrElement, {title})`, `drawer.close()`, `drawer.body()`, `drawer.isOpen()` | Free-form drawer content (no URL change; prefer `registerDetail` for bookmarkable content). |
| `panel.open(html)`, `panel.close()`, `panel.el()` | The map's side panel. |

## Theme: `CW.theme`

All colors are CSS custom properties on `:root`, each `light-dark(light, dark)`, so they follow `color-scheme`. `<html data-theme="light">` or `"dark"` forces one; without it the OS setting applies. The choice is saved in `localStorage['cw-theme']` and restored before first paint.

Variables: `--bg --ink --mute --blue --blue2 --land --line --lnk --hl --u --c --red --cat1…--cat6 --neu --card --sk --ex --inc --hdr-ink --tip-bg --tip-ink --sec-land --pill-u --pill-c --side-u --side-c --shadow`.

| Member | Description |
|---|---|
| `get()` | `'auto'`, `'light'` or `'dark'`. |
| `effective()` | `'light'` or `'dark'` actually shown. |
| `set('light' / 'dark' / 'auto')` | Switch theme; recomputes canvas colors and redraws; emits `theme`. |
| `color(name)` | Resolved `rgb()` of a variable, e.g. `color('hl')`. |
| `colors()` | The canvas palette: `{cat[6], r, s, e, u, c, ink, bg, hl, mute, inc, line}`. |
| `refresh()` | Re-read variables after a module overrides them. |

```css
/* modules/theme.css: per-theme overrides */
:root[data-theme=dark] { --hl: #ffd166; }
```

## Map: `CW.map`

| Member | Description |
|---|---|
| `addLayer(name, drawFn, {zIndex = 45, enabled = true})` | Draw on the map canvas every frame. Same name replaces. Returns `{remove(), setEnabled(bool), enabled}`. With no layers the original render path runs unchanged. |
| `removeLayer(name)`, `layers()` | Remove / list `{name, zIndex, enabled}`. |
| `redraw()` | Request a frame (coalesced; no-op during playback, which redraws anyway). Call when a layer's own state changes. |
| `setDate(iso)` | Jump to a date (`'1863-07-01'`, `'1863-07'`, a `Date`, or a day number). Clamped to `range()`. Updates the URL. |
| `getDate()` | `'YYYY-MM-DD'`. `getTime()` gives the fractional day number. |
| `range()` | `{start:'1861-01-01', end:'1865-06-30'}`. |
| `onDateChange(fn)` | `fn(iso, {t, playing})` when the day changes. Returns unsubscribe. |
| `play()`, `pause()`, `toggle()`, `isPlaying()` | Playback. |
| `setSpeed(daysPerSecond)`, `getSpeed()` | Adds a menu option if the value is not one of 1, 3, 7, 30. |
| `flyTo(lon, lat, k = 4, {duration = 750})` | Animate the view to centre `lon,lat` at zoom factor `k` (1 = whole country). `duration: 0` jumps. |
| `fitBounds([[lon0,lat0],[lon1,lat1]], {padding = 1.2, duration})` | Fit an area. |
| `resetView()` | Whole country. |
| `getView()` | `{lon, lat, k, viewBox}`. |
| `project([lon, lat])` | Screen position `[x, y]` in CSS pixels relative to the map canvas, or `null` outside the projection. |
| `projectRaw([lon, lat])` | Position in map units (the 975×610 Albers USA viewBox). |
| `invert([x, y])` | Screen pixels → `[lon, lat]`. |
| `focus(spec)` | `'event/<id>'` (select it, jump to its date and zoom in), `'unit/<id>'` (follow), `'campaign/<id>'`, a bare id of any of these, or `'lon,lat[,k]'`. |
| `follow(unitId | null)`, `showCampaign(id)`, `pickEvent(id)` | Same as the UI actions. |
| `state` | Snapshot `{t, date, playing, camp, campaignId, follow, pick, filters, chap, fade}`. |
| `canvas`, `container` | The `<canvas>` and `#mapbox` elements. |

### Draw functions

`drawFn(ctx, tf, state)` is called inside the render loop, after the canvas is cleared, between the built-in passes by `zIndex`:

| zIndex | Built-in pass |
|---|---|
| 10 | campaign areas |
| 20 | regiment markers and tails |
| 30 | engagements (dots, rings) and battle labels |
| 40 | campaign labels |
| 50 | city labels |

A layer with `zIndex: 35` draws above the engagements and below campaign labels; anything ≥ 50 draws on top. `ctx` is in CSS pixels (device-pixel scaling already applied) and is `save()`d/`restore()`d around each layer. A layer that throws is logged and skipped.

`tf` (reused each frame; do not keep it):

| Field | Description |
|---|---|
| `k`, `x0`, `y0`, `viewBox` | Screen = `(mapUnit − x0) * k`. |
| `width`, `height`, `dpr` | Canvas size in CSS px, device pixel ratio. |
| `radiusScale` | Scale the app uses for event dots. |
| `colors` | Canvas palette (see `CW.theme.colors()`). |
| `project([lon,lat])` | Screen `[x, y]` or null. |
| `toScreen([mx, my])` | Map units → screen. |
| `label(text, [lon,lat], {r, color, size})` | Draw a halo label beside a point, avoiding every label drawn so far this frame (battle, campaign, city labels). Returns `false` if there was no room. |
| `collides([x0,y0,x1,y1])`, `reserve(box)` | Test / claim a screen box in the shared label-collision list. `reserve` returns false if taken. |
| `addHit(h)` | Make something hoverable/clickable this frame: `{x, y, r, html, onClick(ev, h)}` (circle) or `{box:[x0,y0,x1,y1], html, onClick}`. `html` may be a string or a function (called on hover only). |

`state` is the same object as `CW.map.state`: `state.date` is the ISO day, `state.t` the fractional day number.

```js
// modules/battle-labels.js: label major battles near the current date
(() => {
  CW.onReady(cw => {
    const major = cw.data.mapEvents().filter(o => o.key);
    cw.map.addLayer('battle-labels', (ctx, tf, st) => {
      for (const o of major) {
        if (o.s > st.t) break;                 // mapEvents is sorted by start
        if (st.t - o.end > 30) continue;
        const p = tf.project([o.lon, o.lat]); if (!p) continue;
        if (tf.label(o.e[1], [o.lon, o.lat], { r: 6, size: 13 }))
          tf.addHit({ x: p[0], y: p[1], r: 8, html: () => cw.util.esc(o.e[1]), onClick: () => cw.openDetail('event', o.e[0]) });
      }
    }, { zIndex: 35 });
  });
})();
```

```js
// modules/date-jump.js: a date picker
(() => {
  CW.onReady(cw => {
    const r = cw.map.range();
    const inp = cw.ui.add('map-controls', Object.assign(document.createElement('input'),
      { type: 'date', min: r.start, max: r.end, value: cw.map.getDate(), className: 'btn' }));
    inp.onchange = () => inp.value && cw.map.setDate(inp.value);
    cw.map.onDateChange(iso => { if (document.activeElement !== inp) inp.value = iso; });
  });
})();
```

## Build

```sh
build/make.sh          # build/index.html = head.html + body.html; syntax-check app.js, modules/*.js, manifest.json; copy index.html, app.js, modules/ to dev/
build/make.sh --site   # also copy to site/civilwar_v3/ (does not commit or push)
```

## Additions by detail

- `CW.registerDetail(type, render, {override: true})`: for a **built-in** type (`event`, `unit`, `campaign`, `person`, `loc`, `cmd`, `vessel`, `naval`) replaces the built-in drawer renderer. `render(box, id)` may return `false` to fall back to the built-in one. `event` while the map tab is shown still uses the map's side panel. Without `override` the call behaves as before. (`modules/detail.js` overrides `unit`, `event`, `campaign`, `person`.)
- `modules/detail.js` exposes `CW.detail = {render(type, id, box), cite(src), shard(kind, id), campaigns()}` and listens for `follow` (`CW.emit('follow', unitId)` follows the unit on the map).

## Design tokens (head.html :root)
Type `--fs-xs/s/sm/m/l/xl/2xl` (11/12/13/14/15/20/22px), `--ff-ui/--ff-text/--ff-mono`; spacing `--sp-1..5`; radii `--r-xs` (cite chips, kbd) `--r-sm` (controls, tooltips) `--r-md` (cards, panels) `--r-pill` (badges, chips) `--r-sheet`; shadows `--sh-1..3`; motion `--dur-1..3`, `--ease-out`, `--ease-in`; controls `--ctl-r/--ctl-pad/--ctl-bg/--ctl-fs` plus `.ctl-sm`; states `--hover` (row hover), `--selected` (active option), `--on-hl` (text on `--hl` fills).
Components: `.badge` (aliases `.pill`, `.dt-tag`; `.u/.c` variants), `.cite-chip` rendered by `CW.ui.cite(src)` / `CW.util.cite(src)` as `DYERn:pN` with the human-readable page in `title`, `.sec-h`, `.fs-m`.
Palette: `--u`/`--c` for Union/Confederate, `--cat1..6` for categorical series; stats' `--st-*` are for categorical series only.

## Tables: `CW.table` (modules/table.js, area C)

```js
const t = CW.table.mount(el, {
  id: 'units',                       // also the search box's data-t, so the router keeps it as q / q-<id>
  columns: [{key, label, align: 'text'|'num'|'date', value: r => sortable, render: r => html, text: r => html (mobile meta line),
             sort: true|false|fn(a,b), width: '120px', priority: 1..3 (3 hides under 1024px and from the mobile meta line), primary: true}],
  rows: [...], filters: [{key, id /* select id = URL key */, label, all: 'All states', options: [[value, label, count]], test: (row, value) => bool}],
  search: {placeholder, text: r => string}, defaultSort: '-deaths', noun: ['unit', 'units'], description: 'one line',
  onRow: r => CW.openDetail('unit', r.id),   // whole-row click and Enter; links inside cells still work
  compact: true,                     // 32px rows, no density toggle or URL sort (use inside detail pages)
  url: true,                         // sort persisted as ?sort=-key[,key2] (hidden <select id="sort">)
  loading: true, empty: 'No units match.', onPaint: tbody => {} });
t.setRows(rows); t.setLoading(true); t.setFilterOptions(key, options); t.setSort('-key'); t.refresh(); t.destroy(); t.state;
CW.table.setDensity('compact'|'comfortable');  // saved in localStorage, mirrored on <html data-density>
CW.table.counts(rows, r => r.state, label?)    // -> [[value, label, n]] for filter options
```
Lists over 500 rows render virtually (window scroll; fixed row height 44/32, 62 on mobile). Under 640px rows become two-line list items.
Sticky headers sit at `var(--sticky-top)`. If `CW.table` is not loaded yet, push a callback to `CW._tq` (app.js does).
