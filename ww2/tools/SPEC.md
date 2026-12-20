# WW2 explorer: curated data spec

All files go in `/Users/parthp/parthpatelc34.github.io/ww2/data/`. Compact JSON (no pretty-print needed, but valid). Dates are ISO `YYYY-MM-DD` (use `-01` / `-15` when only month known, and set `"dp":"m"` for month precision).

## Shared codes
- **id of a battle/operation**: slug of its English Wikipedia article title: lowercase ASCII, non-alphanumerics → `-`, e.g. `battle-of-stalingrad`, `operation-overlord`, `attack-on-pearl-harbor`. Always also give `wiki` (full en.wikipedia URL).
- **Theater `th`**: `W` Western Europe (1939–40 West, 1944–45 NW Europe, Norway), `E` Eastern Front (incl. Finland, Balkans 1944–45 Soviet ops), `M` Mediterranean, North Africa, Italy, Balkans 1940–41, Middle East, `A` Atlantic and Arctic naval / air war over Germany = `G` (strategic bombing), `P` Pacific Ocean, `C` China (Second Sino-Japanese War from 1937, incl. Manchuria 1945), `B` Burma–India–SE Asia mainland, `H` home front / political / other.
- **Side / winner `w`**: `A` Allied victory, `X` Axis victory, `I` inconclusive/stalemate.
- **Country codes**: ISO 3166-1 alpha-3 for modern successor (`DEU`, `SUN` for USSR, `YUG` Yugoslavia, `CSK` Czechoslovakia, `GBR`, `USA`, `JPN`, `ITA`, `CHN` Republic of China, `IND` British India, …). Map matching uses `num` = ISO numeric of the modern country/countries (world-atlas ids); for USSR give list of all successor nums.
- Every record has `src`: array of short source citations (author, title, year, or URL). Figures must be real, standard published figures (Wikipedia infobox values and their cited sources, Krivosheev, Overy, Harrison, Ellis *World War II: A Statistical Survey*, Glantz, Zaloga, Frank, Clodfelter, CWGC, USHMM, etc.). Never invent precision; use ranges `[low,high]` where sources disagree. Omit a field rather than guess.

## Files

### battles.json — principal battles and operations (target 200+, all theaters, 1937–1945)
`[{id, n (name), wiki, s (start), e (end), dp?, la, lo (lat/lon of battle center, 2 decimals), th, camp (campaign name, consistent strings e.g. "Operation Barbarossa", "Guadalcanal campaign", "Western Desert campaign"), w, kind ("battle"|"operation"|"siege"|"naval"|"air"|"amphibious"|"bombing"|"uprising"), allies:[country codes], axis:[country codes], cA:[commanders Allied], cX:[commanders Axis], strA, strX (men; may be [low,high]), tanksA?, tanksX?, aircraftA?, aircraftX?, ships?, losA:{k,w,m,c,t}, losX:{k,w,m,c,t} (killed, wounded, missing, captured, total; any subset; numbers or [low,high]), civ? (civilian deaths), figs:[{src, A, X, note?}] (2–4 different sources' total-casualty estimates per side where they differ — this powers a "how sure are we?" view), res (one-line result), sig (2–4 sentence significance, plain and factual), turn? (true if a widely accepted turning point)}]`

### countries.json — every belligerent and major neutral (target 60+)
`[{c (code), n, num:[iso numeric…], side:"A"|"X"|"N", join (date entered war), sw? {d, to:"A"|"X"|"N", note} (e.g. Italy 1943, Romania 1944, Finland 1944, Bulgaria), end?, pop39, mob (mobilized), mil:[low,high] military dead, civ:[low,high] civilian dead (incl. Holocaust and war-related famine/disease where standard), jew? (Jewish victims of the Holocaust from this country), wia?, pow?, pctPop? (total dead as % of 1939 pop), gdp38? (Harrison, 1990 int'l $bn), note (2 sentences), src}]`

### series.json — numbers over time
```
{ prod:{years:[1939..1945], aircraft:{USA:[..],GBR:[..],SUN:[..],DEU:[..],JPN:[..],ITA:[..]}, tanks:{same}, artillery?:{}, warships?:{}, merchant?:{} (GRT launched), steel?:{} (million t), coal?, oil?, gdp:{} (Harrison $bn 1990), src:[]},
  atlantic:{months:["1939-09",...,"1945-05"], sunk_grt:[..] (Allied+neutral merchant tonnage lost to all causes, monthly), sunk_n?:[..], uboats_lost:[..], uboats_ops?:[..], src},
  bombing:{months?/years, raf_t:[..], usaaf_t:[..] tonnage dropped on Germany/Europe, japan_t?, src},
  sov_losses?:{periods:[...], irrecoverable:[..], src} (Krivosheev by operation period),
  holocaust:{by_year?:{}, by_method?:[{k,n}], src},
  armies:{dates:[..], strengths per country (millions in uniform), src}
}
```

### control.json — who held what, for map shading
`{countries:[{num:[iso numeric], n, st:[{a:date,b:date|null,s}]}]` with `s` one of `ax` (Axis member), `occ` (occupied/annexed by Axis), `part` (partly occupied), `al` (Allied, free), `neu`, `lib` (liberated). Cover all of Europe, N Africa, Middle East, Asia-Pacific countries whose status changed. Plus:
`fronts:{eastern:[{d, line:[[lon,lat],...]}] (≥16 dates from 1941-06-22 to 1945-05-08, Baltic→Black Sea or Barents→Caucasus, ~20–40 points each), italy:[...], west:[...] (1944-06 to 1945-05), china:[...] (Japanese-held front 1937–45, ≥8 dates), burma:[...]}`,
`japan:[{d, poly:[[lon,lat],...]}]` (outer perimeter of Japanese-controlled Pacific at ≥10 dates, simplified polygon), `axisEurope:[{d, poly}]` (optional simplified outline of Axis-controlled Europe at key dates).
Be approximate but geographically sensible (lines on land, follow known front positions).

### stories.json — scroll-driven stories + guided tour
`{stories:[{id, t (title), when, dek (1 sentence), ch:[{h (heading), a (from date), b (to date), box:[west,south,east,north], mark:[battle ids per battles.json slug rule], txt (80–140 words, factual, vivid, plain)}] (6–10 chapters)}] (14 stories: Blitzkrieg Poland & France; Battle of Britain & Blitz; Barbarossa to Moscow; Stalingrad; Kursk & Bagration; North Africa; Italy; Pearl Harbor & Japan's advance; Midway & Guadalcanal; Island hopping to Okinawa; China's war 1937–45; Battle of the Atlantic; D-Day to the Rhine; Fall of Berlin; The Holocaust; Hiroshima, Nagasaki and surrender — pick 14+),
 tour:[{d (date), box, mark?, txt (2–3 sentences)}] (25 stops 1937–1945)}`

### people.json — curated key figures (target 150)
`[{id (wiki slug), n, wiki, c (country code), side, role (e.g. "Field Marshal, Army Group Centre"), born, died, rank?, battles:[battle ids], bio (2–3 sentences), fate? (e.g. "Executed at Nuremberg 1946")}]`
