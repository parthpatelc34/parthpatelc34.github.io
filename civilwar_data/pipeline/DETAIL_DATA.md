# Detail data (`x/`) for civilwar_v3

Built by `prep_detail.py <master_csv_dir> <site_dir>` (runs in `publish.sh` right after `prep_site.py`). Everything here comes from the master CSVs; no page text from chunks/ or text/ is included.

## Conventions
- **Ids** are the master ids: units `U…`, events `E…`, persons `P…`, locations `L…`, campaigns are slugs (`gettysburg-1863`), opposing forces `O…`, naval events `N…`, commands `C…`.
- **Shard** of a U/E/P id = `('0'+(parseInt(id.slice(1,3),16)%64).toString(16)).slice(-2)`, which gives `00`..`3f`. Fetch `x/unit/<shard>.json`, `x/event/<shard>.json` or `x/person/<shard>.json`. Each one is an object keyed by id.
- **Dates** are ISO strings as given in the data (`1863-07-01`, `1863-07`, or `1863`).
- **Coords** are `[lon, lat]` rounded to 3 decimals, or null.
- **src** is a compact citation string: `2:32,160;3:35` means DYER2:p32, DYER2:p160, DYER3:p35. Render each page as `DYER<part>:p<page>`.
- Empty or null fields are left out of objects. Trailing empty slots are cut from arrays, so read array positions defensively.
- Union loss arrays are `[killed, wounded, captured_missing, aggregate]`.

## x/unit/<shard>.json  `{unit_id: {...}}`
`n` designation, `s` state, `a` arm, `ec` echelon, `td` type detail, `tm` term, `op`/`od` organized place and date, `mi` mustered in, `mo`/`mop` mustered out date and place, `f` fate, `dc` designation changes (JSON string), `cw` consolidated with (JSON string), `lt` loss totals object (officers_killed, enlisted_killed, officers_disease, enlisted_disease, total), `src`.
- `sv` service timeline, in date order: `[date_start, date_end, text, event_id|null, [lon,lat]|null, src, service_type, detachment]`. When `text` is `''`, use the event's name (core.json events).
- `at` attachments: `[from, to, brigade, division, corps, army, department, district_or_post, other_command, part(1|3), src, detachment]`.
- `ls` loss records: `[record_kind, killed, wounded, captured_missing, aggregate, officers_killed, enlisted_killed, disease, event_id, src, flag]`. `flag` is `sum_mismatch` or `editor_actual_total`.
- `ev` events, in date order: `[event_id, detachment, corroboration(II|III|II+III)]`.
- `cp` campaign ids.
- `tk` "follow the regiment" route: an ordered list of `[date, lon, lat, event_id|null]`. It is built from geocoded service rows (multi-place marches are spread over their date span) plus movements. Repeated stays at the same place are collapsed.

## x/event/<shard>.json  `{event_id: {...}}`
`n` name, `t` type, `c` class (0 combat, 1 operation, 2 movement, 3 campaign, 4 administrative), `d0`/`d1` dates, `dr` raw date, `st` state, `pl` places `[[location_id, name, [lon,lat]|null]]`, `xy` main coords, `cp` campaign ids, `cpn` campaign name as printed, `uu` Union unit ids, `uk` Union losses, `ok` opposing losses, `us`/`os` strengths, `ops` opposing side, `of` opposing forces `[[id, name, kind, src]]`, `lr` loss records `[kind, k, w, cm, agg, src, flag]`, `nv` naval links `[[naval_event_id, name, action_type, src]]`, `r` result, `src`, `nb` nearby events `[[event_id, km, day_offset]]` (up to 10, within ±7 days and 150 km, ranked by km/150 + |days|/7).

## x/campaigns.json  `{campaign_id: {...}}`
`n`, `th` theater, `k` kind, `d0`/`d1`, `st` states, `par` parent id, `al` aliases, `ev` event ids in date order, `un` unit ids, `hull` convex hull `[[lon,lat],…]` of the geocoded non-campaign events, `uk` summed Union losses of the events, `rec` the campaign-record event ids.

## x/person/<shard>.json  `{person_id: {...}}`
`n`, `sd` side, `b` branch, `rk` ranks, `f` fate, `va` variants, `src`, `cmd` commands held, by date: `[command_id, command_name, command_type, rank, from, to, src, inferred(0|1)]`, `ro` roles as printed `[role, command_or_unit_raw, from, to]`.

## x/search.json
`{v, cols, abbr, ord, rows}`. Each row is `[type(u|e|c|p|l), id, display_name, tokens, year(0 = unknown), weight]`. Rows are sorted by type and then by weight, highest first.
- `tokens` holds only the extra normalized tokens: tokens from variants, aliases and nicknames that are not already in the name, plus the expansions of abbreviations in the name. Build the full token set for a row as `norm(display_name)` + `tokens`.
- `norm`: lowercase, `&` becomes ` and `, apostrophes are dropped, any other non-alphanumeric character becomes a space, and dotted initials are split (`N.Y.` → `n y`).
- Queries: normalize the query the same way, then expand it with `abbr` (single tokens, or two or three single-letter tokens such as `n y` → `new york`) and `ord` (`2d` → `second`). Match by token prefix and rank by weight.
- Places (`l`) are the geocoded locations. Their display name is `Name, ST`.

## x/stats.json
Each aggregate carries the ids behind it, or a filter `f` that the tables tabs can apply (`t` = tab, plus field values; `<key>` and `<col>` are placeholders for the row key and column).
- `losses_by_state` `{ST: {k, dis, pr, acc, oth, agg, src, f}}`, from the Part I state table (DYER1:p8).
- `losses_by_month` `rows{YYYY-MM: [k, w, cm, agg, [event_ids sorted by aggregate]]}`, from Union event losses.
- `losses_by_year` `rows{YYYY: [k, w, cm, agg, n_events]}`. Filter events by year.
- `losses_by_event_type` `rows{type: [n_events, k, w, cm, agg, [event_ids_with_losses]]}`.
- `casualties_cumulative` `rows[[month, k, w, cm, agg]]`.
- `events_per_month_by_class` `rows{YYYY-MM: [combat, operation, movement, campaign, administrative]}`.
- `top_regiments_killed` `rows[[unit_id, name, killed_and_died_of_wounds, disease, total, record_kind, src]]`, the top 100. Dyer's "killed" means killed and mortally wounded.
- `units_by_state_arm` `rows{ST: {arm: count}}`, with filter `{t:'units', state, arm}`.

## x/labels.json
`{cols, rows}`. Each row is `[event_id, label, name, lon, lat, d0, d1, tier, union_aggregate, n_units, src]`. There are 150 combat events, ranked by Union aggregate + 40×units + a type bonus (battle 3000, siege 2000, assault 1000, engagement 600). Tiers: 1 is the top 25, 2 is the next 45, 3 is the rest. Short labels are deduplicated by (label, year).
