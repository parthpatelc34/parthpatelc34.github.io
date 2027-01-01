/* Timeline tab: what is coming up, and who was alive when. */
(function () {
  'use strict';
  const el = (tag, text, cls) => { const e = document.createElement(tag); if (text !== undefined) e.textContent = text; if (cls) e.className = cls; return e; };
  const year = s => { const p = Family.parseDate(s); return p && p.y; };

  function coming(box, t, open) {
    box.textContent = '';
    const list = Family.upcoming(t, 60);
    if (!list.length) return void box.append(el('p', 'Nothing in the next 60 days. Birthdays need a day and month; for anniversaries, add a marriage date from a person’s panel.', 'note'));
    for (const e of list) {
      const row = el('button', undefined, 'event');
      row.type = 'button';
      const when = e.away === 0 ? 'Today' : e.away === 1 ? 'Tomorrow' : e.when.toLocaleDateString(undefined, { day: 'numeric', month: 'short' });
      const what = e.type === 'birthday' ? (e.years ? `turns ${e.years}` : 'birthday') : (e.years ? `${e.years} years married` : 'anniversary');
      row.append(el('b', when), el('span', e.ids.map(id => FT.name(t.people[id])).join(' and ')), el('i', what));
      row.addEventListener('click', () => open(e.ids[0]));
      box.append(row);
    }
  }

  function years(box, t, { at, limit, open }) {
    box.textContent = '';
    const now = new Date().getFullYear();
    let list = [];
    for (const p of Object.values(t.people)) {
      const b = year(p.birth);
      if (!b) continue;
      const d = year(p.death), alive = !d && Family.living(p);
      list.push({ p, b, d, alive, end: d || (alive ? now : null) });
    }
    const undated = Object.keys(t.people).length - list.length;
    if (!list.length) return void box.append(el('p', 'Add birth years to see people on a timeline.', 'note'));
    const first = Math.min(...list.map(x => x.b)), last = Math.max(now, ...list.map(x => x.end || x.b));
    if (at) list = list.filter(x => x.b <= at && (x.end ? at <= x.end : at - x.b <= 90));
    list.sort((a, c) => a.b - c.b);
    const pct = y => ((y - first) / Math.max(1, last - first) * 100).toFixed(2) + '%';
    box.append(el('p', (at ? `${list.length} alive in ${at}` : `${list.length} with a birth year, ${first} to ${last}`) +
      (undated ? ` · ${undated} without one are not shown` : ''), 'note'));
    for (const x of list.slice(0, limit)) {
      const row = el('button', undefined, 'life');
      row.type = 'button';
      const note = at ? `age ${at - x.b}${x.end ? '' : '?'}` : `${x.b}–${x.d || (x.alive ? '' : '?')}`;
      const track = el('span', undefined, 'track');
      const bar = el('i', undefined, x.end ? (x.alive ? 'bar-alive' : '') : 'bar-unknown');
      bar.style.left = pct(x.b);
      bar.style.width = `max(4px, calc(${pct(x.end || Math.min(x.b + 40, last))} - ${pct(x.b)}))`;
      track.append(bar);
      if (at) { const mark = el('u'); mark.style.left = pct(at); track.append(mark); }
      row.append(el('span', FT.name(x.p), 'who'), track, el('span', note, 'when'));
      row.addEventListener('click', () => open(x.p.id));
      box.append(row);
    }
    return list.length > limit;
  }

  window.Timeline = { coming, years };
})();
