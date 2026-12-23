/* detail.js: full record pages for units, events, campaigns and persons in the drawer.
   Routes: #unit/<id>, #event/<id> (drawer when not on the map), #campaign/<id>, #person/<id>.
   Data: x/unit, x/event, x/person shards, x/campaigns.json (see DETAIL_DATA.md). */
(() => {
  const CW = window.CW;
  const esc = s => String(s == null ? '' : s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const fmt = d => (CW.util && CW.util.fmt ? CW.util.fmt(d) : d) || '';
  const TAGS = { GARRISON_ACTION: 'Garrison', MUSTERED_OUT: 'Mustered out', MUSTERED_IN: 'Mustered in', ORGANIZING: 'Organizing', ORGANIZED: 'Organized' };
  const tag = c => TAGS[c] || String(c || '').replace(/_/g, ' ').toLowerCase().replace(/^./, m => m.toUpperCase());
  const rng = (a, b) => a && b && a !== b ? fmt(a) + ' – ' + fmt(b) : fmt(a || b);
  const num = n => n == null || n === '' ? '' : (+n).toLocaleString();
  const KINDDIR = { U: 'unit', E: 'event', P: 'person' };
  const cache = {};
  const getJSON = url => cache[url] || (cache[url] = fetch(url).then(r => { if (!r.ok) throw new Error(url + ' ' + r.status); return r.json(); }).catch(e => { delete cache[url]; throw e; }));
  const shardOf = id => ('0' + (parseInt(id.slice(1, 3), 16) % 64).toString(16)).slice(-2);
  const rec = id => { const k = KINDDIR[id[0]]; if (!k || !/^[UEP][0-9a-f]{4,}$/i.test(id)) return Promise.resolve(null); return getJSON(`x/${k}/${shardOf(id)}.json`).then(o => o[id] || null).catch(() => null); };
  const campaigns = () => getJSON('x/campaigns.json').catch(() => ({}));

  /* citations: '2:32,160;3:35' -> DYER2:p32 DYER2:p160 DYER3:p35 badges */
  function cite(src, max = 6) {
    if (!src) return '';
    const pages = [];
    String(src).split(';').forEach(part => { const [k, v] = part.split(':'); (v || '').split(',').forEach(p => p && pages.push(`DYER${k}:p${p.trim()}`)); });
    if (!pages.length) return '';
    const shown = pages.slice(0, max).map(p => `<span class="cite-chip" title="${p.replace(/^DYER(\d):p/, (m, k) => 'Dyer Pt. ' + ['', 'I', 'II', 'III'][k] + ', PDF p. ')}">${p}</span>`).join('');
    const more = pages.length > max ? `<span class="cite-chip dt-more" title="${esc(pages.slice(max).join(' '))}">+${pages.length - max}</span>` : '';
    return `<span class="dt-cites" title="Dyer's Compendium page citation">${shown}${more}</span>`;
  }
  const L = (type, id, label) => `<a class="dt-a" href="${CW.route.href(type + '/' + id)}" data-dt="${type}" data-id="${esc(id)}">${esc(label)}</a>`;
  const evName = id => { const e = id && CW.data.event(id); return e ? e.name : ''; };
  const evLink = id => { const n = evName(id); return n ? L('event', id, n) : esc(id || ''); };
  const unLink = id => { const u = id && CW.data.unit(id); return u ? L('unit', id, u.name) : esc(id || ''); };
  const cpLink = id => { const c = id && CW.data.campaign(id); return c ? L('campaign', id, c.name) : esc(id || ''); };
  const kv = rows => '<dl class="dt-kv">' + rows.filter(r => r && r[1] != null && r[1] !== '').map(([k, v, s]) => `<dt>${k}</dt><dd>${v}${s ? ' ' + cite(s) : ''}</dd>`).join('') + '</dl>';
  const sec = (title, html, n) => html ? `<section class="dt-sec"><h3>${title}${n != null ? ` <span class="dt-n">${num(n)}</span>` : ''}</h3>${html}</section>` : '';
  const more = (items, k = 40) => items.length <= k ? items.join('') : items.slice(0, k).join('') + `<details class="dt-moreitems"><summary>Show ${items.length - k} more</summary>${items.slice(k).join('')}</details>`;
  const lossCells = a => [0, 1, 2, 3].map(i => `<td>${num(a && a[i])}</td>`).join('');
  const parseJ = s => { try { return typeof s === 'string' ? JSON.parse(s) : s; } catch (e) { return null; } };
  const head = (kind, title, sub) => `<div class="dt-head"><div class="dt-kind">${kind}</div><h2>${esc(title)}</h2>${sub ? `<div class="dt-sub">${sub}</div>` : ''}</div>`;
  const loading = t => `<div class="dt-wrap">${head('', t || 'Loading…')}<p class="dt-load">Loading record…</p></div>`;
  const stName = s => (CW.util.states && CW.util.states[s]) || s || '';

  let token = 0;
  function render(type, id, box) {
    const my = ++token;
    box.innerHTML = loading();
    const done = html => { if (my !== token) return; box.innerHTML = `<div class="dt-wrap dt-${type}">${html}</div>`; afterRender(box); };
    const fail = e => { if (my !== token) return; console.warn('[detail]', e); box.innerHTML = `<div class="dt-wrap"><h2 class="dt-h">Record not found</h2><p><span class="cite-chip">${esc(id)}</span></p><p class="note">This record could not be loaded.</p></div>`; };
    const fn = { unit: unitPage, event: eventPage, campaign: campaignPage, person: personPage }[type];
    Promise.resolve().then(() => fn(id)).then(done, fail);
  }

  /* ---------------- unit ---------------- */
  async function unitPage(id) {
    const [x, cps] = await Promise.all([rec(id), campaigns()]);
    const core = CW.data.unit(id);
    if (!x && !core) return head('Unit', id) + '<p class="dt-load">No record for this unit.</p>';
    const u = x || {};
    const name = u.n || core.name;
    const sub = [stName(u.s || core.state), (u.a || core.arm || '').replace(/_/g, ' '), u.ec, u.td].filter(Boolean).map(esc).join(' · ');
    const lt = u.lt || {};
    const dcs = (parseJ(u.dc) || []).map(d => { const nm = d.to || d.new || d.new_designation_raw || d.unit_raw || d.designation; return nm ? esc([d.date && fmt(d.date), nm + (d.notes ? ` (${d.notes})` : '')].filter(Boolean).join(': ')) : ''; }).filter(Boolean);
    const cws = (parseJ(u.cw) || []).map(d => esc([d.date && fmt(d.date), d.unit_raw].filter(Boolean).join(': ')));
    let h = head('Unit', name, sub);
    const hasTrack = (u.tk && u.tk.length > 1) || (core && core.hasTrack);
    h += `<div class="dt-actions">${hasTrack && !CW.follow ? `<button class="btn dt-btn" data-act="follow" data-id="${esc(id)}">Follow on map</button>` : ''}<button class="btn dt-btn" data-act="copy">Copy link</button></div>`;
    h += kv([
      ['Organized', [u.op, u.od && fmt(u.od)].filter(Boolean).map(esc).join(', '), u.ops || null],
      ['Term', esc(u.tm || '')],
      ['Mustered in', esc(u.mi ? fmt(u.mi) : '')],
      ['Mustered out', [u.mo && fmt(u.mo), u.mop].filter(Boolean).map(esc).join(', ')],
      ['Fate', esc(u.f || '')],
      ['Designations', dcs.join('<br>')],
      ['Consolidated', cws.join('<br>')],
      ['Deaths', lt.total != null ? `${num(lt.total)} total` + [lt.officers_killed != null && `officers killed ${num(lt.officers_killed)}`, lt.enlisted_killed != null && `enlisted killed ${num(lt.enlisted_killed)}`, (lt.officers_disease != null || lt.enlisted_disease != null) && `disease ${num((+lt.officers_disease || 0) + (+lt.enlisted_disease || 0))}`].filter(Boolean).map(s => ' · ' + s).join('') : (core && core.deaths ? num(core.deaths) : ''), lt.src || null]
    ]);
    let mm = ''; try { mm = miniMap(u.tk || []); } catch (e) { console.warn('[detail] route map', e); }
    if (u.tk && u.tk.length > 1 && mm) h += sec('Route', mm + `<p class="dt-note">${num(u.tk.length)} stops, ${esc(fmt(u.tk[0][0]))} to ${esc(fmt(u.tk[u.tk.length - 1][0]))}. Positions are drawn from the service record.</p>`);
    // service timeline grouped by year
    const sv = u.sv || [];
    if (sv.length) {
      const by = {};
      sv.forEach(r => { const y = String(r[0] || r[1] || '').slice(0, 4) || '—'; (by[y] = by[y] || []).push(r); });
      const html = Object.keys(by).sort((a, b) => a === '—' ? -1 : b === '—' ? 1 : a.localeCompare(b)).map(y => `<div class="dt-year"><div class="dt-yl">${esc(y === '—' ? 'Undated' : y)}</div><ol class="dt-tl">${by[y].map(r => {
        const txt = r[2] || evName(r[3]) || '';
        const t = r[3] && evName(r[3]) ? L('event', r[3], txt) : esc(txt);
        return `<li class="dt-tl-${esc((r[6] || '').replace(/[^a-z]/gi, ''))}"><span class="dt-d">${esc(rng(r[0], r[1]))}</span> ${t}${r[7] ? ` <span class="dt-tag">${esc(tag(r[7]))}</span>` : ''}${r[6] ? ` <span class="dt-tag">${esc(tag(r[6]))}</span>` : ''} ${cite(r[5], 2)}</li>`;
      }).join('')}</ol></div>`).join('');
      h += sec('Service', html, sv.length);
    }
    // attachments chain
    const at = (u.at || []).slice().sort((a, b) => String(a[0] || '').localeCompare(String(b[0] || '')));
    if (at.length) {
      const items = at.map(r => {
        const chain = [r[2], r[3], r[4], r[5]].filter(Boolean).map(esc).join(' <span class="dt-sep">›</span> ');
        const other = [r[6] && 'Dept. of ' + r[6], r[7], r[8]].filter(Boolean).map(esc).join('; ');
        return `<li><span class="dt-d">${esc(rng(r[0], r[1]))}</span><span class="dt-sep" aria-hidden="true"> · </span><span class="dt-chain">${chain || other}${chain && other ? ` <span class="dt-note">(${other})</span>` : ''}${r[11] ? ` <span class="dt-tag">${esc(tag(r[11]))}</span>` : ''}</span> ${cite(r[10], 2)}</li>`;
      });
      h += sec('Attachments', `<ol class="dt-chainlist">${more(items, 25)}</ol>`, at.length);
    }
    // losses
    const ls = u.ls || [];
    if (ls.length) {
      h += sec('Losses', `<div class="dt-tw"><table class="dt-t"><thead><tr><th>Record</th><th>Killed</th><th>Wounded</th><th>Capt./missing</th><th>Total</th><th>Off. killed</th><th>Enl. killed</th><th>Disease</th><th>Source</th></tr></thead><tbody>${ls.map(r => `<tr><td>${r[8] ? evLink(r[8]) : esc((r[0] || '').replace(/_/g, ' '))}${r[10] ? ` <span class="dt-tag" title="${esc(r[10])}">${r[10] === 'sum_mismatch' ? 'sum differs' : 'editor total'}</span>` : ''}</td>${[1, 2, 3, 4, 5, 6, 7].map(i => `<td>${num(r[i])}</td>`).join('')}<td>${cite(r[9], 2)}</td></tr>`).join('')}</tbody></table></div>`, ls.length);
    }
    // battles fought
    const ev = (u.ev || []).filter(r => { const e = CW.data.event(r[0]); return e && e.cls === 0; });
    if (ev.length) {
      const items = ev.map(r => { const e = CW.data.event(r[0]); return `<li><span class="dt-d">${esc(rng(e.start, e.end))}</span> ${L('event', e.id, e.name)}${r[1] ? ` <span class="dt-tag">${esc(r[1])}</span>` : ''}${r[2] ? ` <span class="dt-tag" title="Found in Dyer Part ${esc(r[2])}">Pt. ${esc(r[2])}</span>` : ''}${e.unionLoss ? ` <span class="dt-note">${num(e.unionLoss)} Union losses</span>` : ''}</li>`; });
      h += sec('Battles and engagements', `<ul class="dt-list">${more(items, 30)}</ul><p class="dt-note">Citations are on each engagement's page and in the service record above.</p>`, ev.length);
    }
    const cp = u.cp || [];
    if (cp.length) h += sec('Campaigns', `<ul class="dt-list dt-cols">${cp.map(c => `<li>${cps[c] ? L('campaign', c, cps[c].n) : cpLink(c)} <span class="dt-note">${esc(cps[c] ? rng(cps[c].d0, cps[c].d1) : '')}</span></li>`).join('')}</ul>`, cp.length);
    if (!sv.length && !at.length && !ev.length) h += `<p class="note">Dyer gives no service record for this unit.${cws.length ? ' See the consolidation above.' : ''}</p>`;
    h += `<p class="dt-foot">Unit record ${cite(u.src, 12)}</p>`;
    return h;
  }

  /* SVG mini map: states (if loaded) plus the route */
  let statesTopo = null;
  function miniMap(tk) {
    const W = 420, H = 260;
    const pts = tk.filter(p => p[1] != null && p[2] != null).map(p => [p[1], p[2]]);
    if (pts.length < 2 || !window.d3) return '';
    const proj = d3.geoAlbersUsa();
    const fc = { type: 'Feature', geometry: { type: 'MultiPoint', coordinates: pts } };
    try { proj.fitExtent([[18, 18], [W - 18, H - 18]], fc); } catch (e) { return ''; }
    if (proj.scale() > 9000) { proj.scale(9000); const c = d3.geoCentroid(fc), p = proj(c); if (p) { const t = proj.translate(); proj.translate([t[0] + W / 2 - p[0], t[1] + H / 2 - p[1]]); } }
    const path = d3.geoPath(proj);
    let bg = '';
    if (statesTopo && window.topojson) { const o = statesTopo.objects[Object.keys(statesTopo.objects)[0]]; bg = `<path class="dt-mm-st" d="${path(topojson.mesh(statesTopo, o)) || ''}"/>`; }
    const xy = pts.map(p => proj(p)).filter(Boolean);
    if (xy.length < 2) return '';
    const d = 'M' + xy.map(p => p[0].toFixed(1) + ',' + p[1].toFixed(1)).join('L');
    const dots = tk.filter(p => p[3] && p[1] != null).map(p => { const q = proj([p[1], p[2]]); return q ? `<circle class="dt-mm-ev" cx="${q[0].toFixed(1)}" cy="${q[1].toFixed(1)}" r="2.6"><title>${esc(fmt(p[0]) + ' · ' + evName(p[3]))}</title></circle>` : ''; }).join('');
    const a = xy[0], b = xy[xy.length - 1];
    return `<svg class="dt-mm" viewBox="0 0 ${W} ${H}" role="img" aria-label="Route of the unit">${bg}<path class="dt-mm-r" d="${d}"/>${dots}<circle class="dt-mm-a" cx="${a[0]}" cy="${a[1]}" r="4"><title>Start ${esc(fmt(tk[0][0]))}</title></circle><circle class="dt-mm-b" cx="${b[0]}" cy="${b[1]}" r="4"><title>End ${esc(fmt(tk[tk.length - 1][0]))}</title></circle></svg>`;
  }

  /* ---------------- event ---------------- */
  function otherNames(nv, name) {
    const list = [].concat(nv || []).join(';').split(';').map(s => s.trim().replace(/[.;,]+$/, '')).filter(Boolean);
    const key = s => s.toLowerCase().replace(/^(the )?(battle|action|engagement|skirmish|siege|assault)( of| at| on| near)? /, '').replace(/,? ?(pa|penna|va|tenn|ga|md|miss|ky|mo|la|ark|n\.? ?c|s\.? ?c|ala|fla|tex|w\.? ?va)\b\.?/g, '').replace(/\b(jan|feb|mar|apr|may|june?|july?|aug|sept?|oct|nov|dec)\w*\.? [\d\- ,'to]+$/, '').replace(/[^a-z0-9]/g, '');
    const seen = new Set([key(name)]), out = [];
    const inv = s => { const m = /^([A-Za-z ]+?),\s*(.+)$/.exec(s); return m && /^(skirmish|skirmishes|raid|action|engagement|affair|battle|siege|expedition|scout|reconnaissance|attack|assault|demonstration|operations?)$/i.test(m[1].trim()); };
    for (const s of list) { if (inv(s)) continue; const k = key(s); if (k && !seen.has(k)) { seen.add(k); out.push(s); } }
    return out.slice(0, 8).join('; ');
  }

  async function eventPage(id) {
    const [x, cps, old] = await Promise.all([rec(id), campaigns(), CW.data.eventDetail ? Promise.resolve(CW.data.eventDetail(id)).catch(() => null) : null]);
    const core = CW.data.event(id);
    if (!x && !core) return head('Event', id) + '<p class="dt-load">No record for this event.</p>';
    const e = x || {};
    const CLS = ['Combat', 'Operation', 'Movement', 'Campaign record', 'Administrative'];
    const name = e.n || core.name;
    const d0 = e.d0 || (core && core.start), d1 = e.d1 || (core && core.end);
    const sub = [esc(e.t || (core && core.type) || ''), esc(rng(d0, d1)), esc(stName(e.st || (core && core.state)))].filter(Boolean).join(' · ');
    let h = head(CLS[e.c != null ? e.c : core && core.cls] || 'Event', name, sub);
    const onMap = core && core.lat != null;
    h += `<div class="dt-actions">${onMap || e.xy ? `<button class="btn dt-btn" data-act="showev" data-id="${esc(id)}" data-date="${esc(d0 || '')}">Show on map</button>` : ''}<button class="btn dt-btn" data-act="copy">Copy link</button></div>`;
    const plSeen = new Set(); const places = (e.pl || []).filter(p => { const k = String(p[1] || '').toLowerCase().trim(); if (plSeen.has(k)) return false; plSeen.add(k); return true; }).map(p => p[0] ? L('loc', p[0], p[1]) : esc(p[1]));
    const o = old || {};
    h += kv([
      ['Date', esc(e.dr ? `${rng(d0, d1)}` : rng(d0, d1)), e.src],
      ['Places', places.join(', ')],
      ['Other names', esc(otherNames(o.nv, name))],
      ['Campaign', (e.cp || []).map(c => cps[c] ? L('campaign', c, cps[c].n) : cpLink(c)).join(', ') || (core && core.campaignId ? cpLink(core.campaignId) : esc(e.cpn || ''))],
      ['Result', esc(e.r || o.r || ''), e.r ? e.src : null],
      ['Summary', esc(String(o.sm || '').split(';').map(x => x.trim()).filter(Boolean).join('; ')), o.sm ? o.src : null]
    ]);
    // forces
    const uc = o.uc ? (Array.isArray(o.uc) ? o.uc.join('; ') : o.uc) : '';
    const oc = o.oc ? (Array.isArray(o.oc) ? o.oc.join('; ') : o.oc) : '';
    const of = (e.of || []).map(r => `<li>${esc(r[1])}${r[2] ? ` <span class="dt-tag">${esc(r[2])}</span>` : ''} ${cite(r[3], 2)}</li>`);
    const uu = e.uu || (core && core.units) || [];
    const forces = `<div class="dt-sides">${e.us || uc || uu.length ? `<div class="dt-side dt-su"><h4>Union</h4>${kv([['Strength', num(e.us), e.us ? e.src : null], ['Commanders', esc(uc), uc ? o.src : null], ['Units', uu.length ? num(uu.length) + ' listed below' : '']])}</div>` : ''}
      <div class="dt-side dt-sc"><h4>${esc(!e.ops || /^(csa|c\.s\.a\.?|confederates?|rebels?)$/i.test(e.ops) ? 'Confederate' : e.ops)}</h4>${kv([['Strength', num(e.os), e.os ? e.src : null], ['Commanders', esc(oc), oc ? o.src : null]])}${of.length ? `<ul class="dt-list">${more(of, 15)}</ul>` : (!e.os && !oc ? '<p class="dt-note">Dyer lists no opposing forces for this event.</p>' : '')}</div></div>`;
    h += sec('Forces', forces);
    // casualties
    const uk = e.uk || (core ? [core.killed, core.wounded, core.missing] : null), ok = e.ok;
    const lr = e.lr || [];
    if ((uk && uk.some(v => v)) || (ok && ok.some(v => v)) || lr.length) {
      let t = `<div class="dt-tw"><table class="dt-t"><thead><tr><th></th><th>Killed</th><th>Wounded</th><th>Capt./missing</th><th>Total</th><th>Source</th></tr></thead><tbody>`;
      if (uk && uk.some(v => v)) t += `<tr><td>Union</td>${lossCells(uk)}<td>${cite(e.src, 2)}</td></tr>`;
      if (ok && ok.some(v => v)) t += `<tr><td>${esc(e.ops || 'Opposing')}</td>${lossCells(ok)}<td>${cite(e.src, 2)}</td></tr>`;
      lr.forEach(r => { t += `<tr class="dt-lr"><td>${esc((r[0] || 'loss record').replace(/_/g, ' '))}${r[6] ? ` <span class="dt-tag">${esc(r[6] === 'sum_mismatch' ? 'sum differs' : 'editor total')}</span>` : ''}</td>${lossCells([r[1], r[2], r[3], r[4]])}<td>${cite(r[5], 2)}</td></tr>`; });
      h += sec('Casualties', t + '</tbody></table></div>');
    }
    // nearby same week
    const dd = d => d === 0 ? 'same day' : `${Math.abs(d)} day${Math.abs(d) === 1 ? '' : 's'} ${d < 0 ? 'earlier' : 'later'}`;
    const nb = (e.nb || []).filter(r => Math.abs(r[2] || 0) <= 7 && CW.data.event(r[0])).sort((a, b) => Math.abs(a[2] || 0) - Math.abs(b[2] || 0) || a[1] - b[1]);
    if (nb.length) h += sec('Nearby the same week', `<ul class="dt-list">${nb.map(r => { const n = CW.data.event(r[0]); return `<li>${L('event', n.id, n.name)} <span class="dt-note">${esc(fmt(n.start))} · ${dd(r[2] || 0)}${r[1] * 0.621 >= 1 ? ` · ${Math.round(r[1] * 0.621)} mi` : ''}</span></li>`; }).join('')}</ul>`, nb.length);
    if (e.nv && e.nv.length) h += sec('Naval actions', `<ul class="dt-list">${e.nv.map(r => `<li>${esc(r[1])} <span class="dt-tag">${esc(r[2] || '')}</span> ${cite(r[3], 2)}</li>`).join('')}</ul>`);
    if (uu.length) {
      const items = uu.map(u => CW.data.unit(u)).filter(Boolean).sort((a, b) => stName(a.state).localeCompare(stName(b.state)) || a.name.localeCompare(b.name, undefined, { numeric: true })).map(u => `<li>${L('unit', u.id, u.name)}</li>`);
      h += sec('Union units engaged', `<ul class="dt-list dt-cols">${more(items, 60)}</ul><p class="dt-note">From the unit service records ${cite(e.src, 4)}</p>`, items.length);
    }
    h += `<p class="dt-foot">Event record ${cite(e.src || o.src, 12)}</p>`;
    return h;
  }

  /* ---------------- campaign ---------------- */
  async function campaignPage(id) {
    const cps = await campaigns();
    const c = cps[id], core = CW.data.campaign(id);
    if (!c && !core) return head('Campaign', id) + '<p class="dt-load">No record for this campaign.</p>';
    const k = c || { n: core.name, th: core.theater, k: core.kind, d0: core.start, d1: core.end, st: (core.states || []).join(';'), ev: core.events || [], un: core.units || [] };
    const recs = await Promise.all((k.rec || []).slice(0, 4).map(rec));
    const srcs = recs.filter(Boolean).map(r => r.src).filter(Boolean).join(';');
    let h = head(k.k === 'campaign' || !k.k ? 'Campaign' : esc(k.k), k.n, [esc(rng(k.d0, k.d1)), esc(k.th ? k.th + ' theater' : ''), esc((k.st || '').split(';').filter(Boolean).map(stName).join(', '))].filter(Boolean).join(' · '));
    h += `<div class="dt-actions"><button class="btn dt-btn" data-act="showcamp" data-id="${esc(id)}">Show on map</button><button class="btn dt-btn" data-act="copy">Copy link</button></div>`;
    h += kv([
      ['Span', esc(rng(k.d0, k.d1))],
      ['Part of', k.par ? (cps[k.par] ? L('campaign', k.par, cps[k.par].n) : cpLink(k.par)) : ''],
      ['Also called', esc((k.al || '').split(';').filter(s => s && s !== k.n).join('; '))],
      ['Union losses', k.uk ? `${num(k.uk[3] || (+k.uk[0] || 0) + (+k.uk[1] || 0) + (+k.uk[2] || 0))} (killed ${num(k.uk[0])}, wounded ${num(k.uk[1])}, captured/missing ${num(k.uk[2])}) <span class="dt-note">summed from the events below</span>` : ''],
      ['Campaign record', (k.rec || []).map(evLink).join(', '), srcs]
    ]);
    const subs = Object.entries(cps).filter(([, v]) => v.par === id);
    if (subs.length) h += sec('Sub-campaigns', `<ul class="dt-list">${subs.map(([cid, v]) => `<li>${L('campaign', cid, v.n)} <span class="dt-note">${esc(rng(v.d0, v.d1))}</span></li>`).join('')}</ul>`, subs.length);
    const ev = (k.ev || []).map(i => CW.data.event(i)).filter(Boolean);
    if (ev.length) {
      const items = ev.map(e => `<li class="dt-cls${e.cls}"><span class="dt-d">${esc(rng(e.start, e.end))}</span> ${L('event', e.id, e.name)}${e.unionLoss ? ` <span class="dt-note">${num(e.unionLoss)} Union lost</span>` : ''}</li>`);
      h += sec('Events in order', `<ol class="dt-tl dt-evl">${more(items, 80)}</ol><p class="dt-note">Each event's page carries its Dyer citation.</p>`, ev.length);
    }
    const un = (k.un || []).map(u => CW.data.unit(u)).filter(Boolean).sort((a, b) => (a.state || '').localeCompare(b.state || '') || a.name.localeCompare(b.name, undefined, { numeric: true }));
    if (un.length) h += sec('Units', `<ul class="dt-list dt-cols">${more(un.map(u => `<li>${L('unit', u.id, u.name)}</li>`), 60)}</ul>`, un.length);
    if (srcs) h += `<p class="dt-foot">Campaign record ${cite(srcs, 12)}</p>`;
    return h;
  }

  /* ---------------- person ---------------- */
  // #person/P<index> (orgs.json row) or #person/P<master hex id>
  let personIdx = null;
  const norm = s => String(s || '').toLowerCase().replace(/[^a-z0-9]/g, '');
  async function masterPersonId(id) {
    if (/^\d+$/.test(id)) id = 'P' + id;
    if (!/^P\d+$/.test(id) || id.length >= 11) return id;
    const org = await CW.data.orgs(); const p = org.persons[+id.slice(1)];
    if (!p) return null;
    if (!personIdx) { const s = await getJSON('x/search.json').catch(() => null); personIdx = {}; if (s) for (const r of s.rows) if (r[0] === 'p') { const n = norm(r[2]); if (!personIdx[n]) personIdx[n] = r[1]; } }
    return personIdx[norm(p[0])] || { orgRow: p };
  }
  async function personPage(id) {
    const m = await masterPersonId(id);
    if (!m) return head('Person', 'Unknown person') + '<p class="dt-load">No record for this person.</p>';
    if (m.orgRow) { // not in x/person: fall back to orgs.json
      const p = m.orgRow, org = CW.data.orgsLoaded(), sur = p[0];
      const cmds = org ? Object.entries(org.cmd).filter(([, c]) => (c.cc || []).some(r => r[0] === sur)) : [];
      return head('Commander', p[0], esc([p[1], p[2]].filter(Boolean).join(' · '))) + kv([['Ranks', esc(p[1] || ''), p[3]], ['Fate', esc(p[2] || ''), p[2] ? p[3] : null]]) +
        sec('Commands', `<ul class="dt-list">${cmds.map(([cid, c]) => { const r = c.cc.find(r => r[0] === sur); return `<li>${L('cmd', cid, c.n)} <span class="dt-note">${esc([r[1], rng(r[2], r[3])].filter(Boolean).join(' · '))}</span> ${cite(c.src, 2)}</li>`; }).join('')}</ul>`, cmds.length) + `<p class="dt-foot">Person record ${cite(p[3], 12)}</p>`;
    }
    const x = await rec(m);
    if (!x) return head('Person', 'Unknown person') + '<p class="dt-load">No record for this person.</p>';
    let h = head('Commander', x.n, [esc(x.sd || ''), esc(x.b || ''), esc(x.rk || '')].filter(Boolean).join(' · '));
    h += kv([['Ranks', esc(x.rk || ''), x.src], ['Fate', esc(x.f || ''), x.f ? x.src : null], ['Also written', esc((x.va || '').split(';').filter(v => v && v !== x.n).join('; '))]]);
    const cmd = x.cmd || [];
    if (cmd.length) h += sec('Commands', `<ol class="dt-tl">${cmd.map(r => `<li><span class="dt-d">${esc(rng(r[4], r[5]) || 'date unknown')}</span> ${r[0] ? L('cmd', r[0], r[1]) : esc(r[1])}${r[2] ? ` <span class="dt-tag">${esc(r[2])}</span>` : ''}${r[3] ? ` <span class="dt-note">${esc(r[3])}</span>` : ''}${r[7] ? ' <span class="dt-tag" title="Dates inferred from the command table">inferred</span>' : ''} ${cite(r[6], 3)}</li>`).join('')}</ol>`, cmd.length);
    const ro = x.ro || [];
    if (ro.length) h += sec('Roles as printed', `<ul class="dt-list">${more(ro.map(r => `<li>${esc(r[0] || '')} ${esc(r[1] || '')} <span class="dt-note">${esc(rng(r[2], r[3]))}</span></li>`), 30)}</ul><p class="dt-note">From the person record ${cite(x.src, 4)}</p>`, ro.length);
    h += `<p class="dt-foot">Person record ${cite(x.src, 12)}</p>`;
    return h;
  }

  /* ---------------- wiring ---------------- */
  function afterRender(box) { const d = document.getElementById('drawer'); if (d) d.scrollTop = 0; }
  const TYPES = ['unit', 'event', 'campaign', 'person'];
  TYPES.forEach(t => CW.registerDetail(t, (box, id) => { render(t, id, box); }, { override: true }));

  // links inside detail pages: open via the router (keeps back/forward); actions
  document.addEventListener('click', ev => {
    const a = ev.target.closest('a[data-dt]');
    if (a && !ev.metaKey && !ev.ctrlKey && !ev.shiftKey && ev.button === 0) { ev.preventDefault(); CW.openDetail(a.dataset.dt, a.dataset.id); return; }
    const b = ev.target.closest('.dt-btn[data-act]');
    if (b) {
      const act = b.dataset.act, id = b.dataset.id;
      if (act === 'follow') { CW.closeDetail(); CW.showTab('map'); if (CW.follow) CW.emit('follow', id); else { CW.emit('follow', id); CW.map.follow(id); } }
      else if (act === 'showev') { const e = CW.data.event(id); CW.closeDetail(); CW.showTab('map'); if (b.dataset.date) CW.map.setDate(b.dataset.date); CW.map.focus('event/' + id); if (e && e.lon != null) CW.map.flyTo(e.lon, e.lat, 6); }
      else if (act === 'showcamp') { CW.closeDetail(); CW.showTab('map'); CW.map.showCampaign(id); const c = CW.data.campaign(id); if (c && c.start) CW.map.setDate(c.start); }
      else if (act === 'copy') { const u = location.href; (navigator.clipboard ? navigator.clipboard.writeText(u) : Promise.reject()).then(() => { b.textContent = 'Copied'; setTimeout(() => b.textContent = 'Copy link', 1200); }, () => prompt('Link', u)); }
      return;
    }
    // whole table rows open their first record link
    const tr = ev.target.closest('.view table tbody tr');
    if (tr && !ev.target.closest('a,button,input,select,label')) {
      const l = tr.querySelector('td a[onclick*="openRec"], td a[data-dt], td a[onclick*="openDetail"]');
      if (l) l.click();
    }
  });

  // wide drawer for these pages
  CW.on('detail', d => { const dr = document.getElementById('drawer'); if (dr) dr.classList.toggle('dt-wide', TYPES.includes(d.type)); });
  CW.on('detailclose', w => { if (w === 'drawer') { const dr = document.getElementById('drawer'); if (dr) dr.classList.remove('dt-wide'); } });

  // map side panel: add "Full record" (drawer, no URL change: the URL already names the event)
  let pickId = null, mo = null;
  function addFull() {
    const el = CW.ui.panel.el && CW.ui.panel.el(); if (!el || !pickId || el.hidden || el.querySelector('.dt-full')) return;
    const b = document.createElement('button'); b.className = 'btn dt-full'; b.textContent = 'Full record ›'; b.dataset.id = pickId;
    b.onclick = () => { const body = CW.ui.drawer.open(''); document.getElementById('drawer').classList.add('dt-wide'); render('event', b.dataset.id, body); };
    const h = el.querySelector('h2,h3'); if (h && h.nextSibling) el.insertBefore(b, h.nextSibling); else el.appendChild(b);
  }
  CW.on('pick', p => {
    pickId = p.id; const el = CW.ui.panel.el && CW.ui.panel.el(); if (!el) return;
    const old = el.querySelector('.dt-full'); if (old) old.remove();
    if (!mo) { mo = new MutationObserver(() => { if (!el.querySelector('.dt-full')) addFull(); }); mo.observe(el, { childList: true }); }
    addFull();
  });
  CW.on('detailclose', w => { if (w === 'event') pickId = null; });

  // table rows look clickable
  CW.onReady(() => { document.body.classList.add('dt-rows'); CW.data.states().then(t => { statesTopo = t; }).catch(() => {}); });

  CW.detail = { render, cite, otherNames, shard: (kind, id) => getJSON(`x/${kind}/${shardOf(id)}.json`), campaigns };
})();
