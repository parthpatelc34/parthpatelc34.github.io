/* GEDCOM 5.5.1 import and export (the format Ancestry, MyHeritage and others use). No DOM. */
(function (root) {
  'use strict';
  const FT = typeof module !== 'undefined' ? require('./model.js') : root.FT;
  const Family = typeof module !== 'undefined' ? require('./family.js') : root.Family;
  const MON = ['JAN', 'FEB', 'MAR', 'APR', 'MAY', 'JUN', 'JUL', 'AUG', 'SEP', 'OCT', 'NOV', 'DEC'];
  const title = m => m[0] + m.slice(1).toLowerCase();
  const PEDI = { adoptive: 'adopted', foster: 'foster', step: 'step' };

  /* "12 Mar 1950" <-> "12 MAR 1950", "c. 1920" <-> "ABT 1920". Other wording is kept as a phrase. */
  function toDate(s) {
    const m = /^(?:(c\.|ca\.|circa|about|abt|~)\s*|(before|bef\.?)\s+|(after|aft\.?)\s+)?(.*)$/i.exec(s.trim());
    const prefix = m[1] ? 'ABT ' : m[2] ? 'BEF ' : m[3] ? 'AFT ' : '';
    const rest = m[4].trim(), p = Family.parseDate(rest);
    const plain = p && p.y && (/^\d{4}$/.test(rest) || /^(\d{1,2}\s+)?[a-z]{3,9}\.?\s+\d{4}$/i.test(rest) ||
      /^[a-z]{3,9}\.?\s+\d{1,2},?\s+\d{4}$/i.test(rest) || (p.m && p.d && /^[\d./-]+$/.test(rest)));
    if (!plain) return `(${s})`;
    return prefix + [p.m && p.d, p.m && MON[p.m - 1], p.y].filter(Boolean).join(' ');
  }
  function fromDate(s) {
    s = s.trim();
    const phrase = /^\((.*)\)$/.exec(s);
    if (phrase) return phrase[1];
    return s.replace(/@#D[A-Z ]+@\s*/g, '')
      .replace(/^(ABT|EST|CAL)\s+/i, 'c. ').replace(/^BEF\s+/i, 'before ').replace(/^AFT\s+/i, 'after ')
      .replace(new RegExp('\\b(' + MON.join('|') + ')\\b', 'g'), title);
  }

  function write(t) {
    const out = [];
    const line = (level, tag, value = '') => {
      // long and multi-line text is split with CONC (same line) and CONT (new line)
      String(value).split(/\r?\n/).forEach((part, i) => {
        const chars = Array.from(part);
        let first = true;
        do {
          const piece = chars.splice(0, 200).join('').replace(/@/g, '@@');
          const head = i === 0 && first ? `${level} ${tag}` : `${level + 1} ${first ? 'CONT' : 'CONC'}`;
          out.push(piece ? `${head} ${piece}` : head);
          first = false;
        } while (chars.length);
      });
    };
    const ids = new Map(Object.keys(t.people).map((id, i) => [id, `@I${i + 1}@`]));
    const fams = Object.values(t.unions), fid = new Map(fams.map((u, i) => [u.id, `@F${i + 1}@`]));
    const ix = FT.index(t);
    out.push('0 HEAD', '1 SOUR FamilyTrees', '1 GEDC', '2 VERS 5.5.1', '2 FORM LINEAGE-LINKED', '1 CHAR UTF-8', '1 SUBM @S1@', '0 @S1@ SUBM', '1 NAME Family Trees user');
    const slash = s => (s || '').replace(/\//g, '-').replace(/@/g, '@@');
    for (const p of Object.values(t.people)) {
      out.push(`0 ${ids.get(p.id)} INDI`);
      const born = p.maiden || p.surname;
      out.push(`1 NAME ${slash(p.given)} /${slash(born)}/`);
      if (p.given) line(2, 'GIVN', p.given);
      if (born) line(2, 'SURN', born);
      if (p.maiden && p.surname) out.push(`1 NAME ${slash(p.given)} /${slash(p.surname)}/`, '2 TYPE married');
      if (p.sex) out.push('1 SEX ' + p.sex.toUpperCase());
      for (const [tag, date, place, flag] of [['BIRT', p.birth, p.birthPlace], ['DEAT', p.death, p.deathPlace, p.deceased]]) {
        if (!date && !place && !flag) continue;
        out.push(`1 ${tag}` + (!date && !place ? ' Y' : ''));
        if (date) line(2, 'DATE', toDate(date));
        if (place) line(2, 'PLAC', place);
      }
      if (p.notes) line(1, 'NOTE', p.notes);
      for (const s of (p.sources || '').split('\n').filter(x => x.trim())) line(1, 'SOUR', s.trim());
      for (const u of ix.parents(p.id)) {
        out.push(`1 FAMC ${fid.get(u.id)}`);
        const k = FT.kindOf(u, p.id);
        if (k !== 'birth') out.push('2 PEDI ' + PEDI[k]);
      }
      for (const u of ix.unions(p.id)) out.push(`1 FAMS ${fid.get(u.id)}`);
    }
    for (const u of fams) {
      out.push(`0 ${fid.get(u.id)} FAM`);
      const [a, b] = u.partners.slice().sort((x, y) => (t.people[x].sex === 'f') - (t.people[y].sex === 'f'));
      if (a) out.push(`1 ${t.people[a].sex === 'f' ? 'WIFE' : 'HUSB'} ${ids.get(a)}`);
      if (b) out.push(`1 WIFE ${ids.get(b)}`);
      for (const c of FT.children(t, u)) out.push(`1 CHIL ${ids.get(c)}`);
      if (u.date) { out.push('1 MARR'); line(2, 'DATE', toDate(u.date)); }
    }
    out.push('0 TRLR');
    return '\ufeff' + out.join('\r\n') + '\r\n';
  }

  /* Lines into a tree of {tag, id, value, kids}. */
  function records(text) {
    const top = { kids: [] }, stack = [top];
    for (const raw of text.replace(/^\ufeff/, '').split(/\r\n?|\n/)) {
      const m = /^\s*(\d+)\s+(?:(@[^@]+@)\s+)?(\w+)(?: (.*))?$/.exec(raw);
      if (!m) continue;
      const level = +m[1], node = { id: m[2], tag: m[3].toUpperCase(), value: (m[4] || '').replace(/@@/g, '@'), kids: [] };
      if (level >= stack.length) continue; // skipped a level: not valid
      stack.length = level + 1;
      const parent = stack[level];
      if (node.tag === 'CONC') parent.value += node.value;
      else if (node.tag === 'CONT') parent.value += '\n' + node.value;
      else parent.kids.push(node);
      stack.push(node);
    }
    return top.kids;
  }

  function read(text) {
    const all = records(text);
    if (!all.length || all[0].tag !== 'HEAD') throw new Error('not a GEDCOM file');
    const kid = (n, tag) => n && n.kids.find(k => k.tag === tag);
    const val = (n, tag) => { const k = kid(n, tag); return k ? k.value.trim() : ''; };
    const byId = new Map(all.filter(r => r.id).map(r => [r.id, r]));
    const t = FT.empty(), people = new Map(), pedigree = new Map(), notes = [];
    const name = n => {
      const m = /^([^/]*)(?:\/([^/]*)\/?)?(.*)$/.exec(n ? n.value : '');
      return { given: (val(n, 'GIVN') || m[1]).trim(), surname: (val(n, 'SURN') || [m[2], m[3]].filter(Boolean).join(' ')).trim() };
    };
    const textOf = n => { const ref = byId.get(n.value.trim()); return (ref ? ref.value || val(ref, 'TITL') : n.value).trim(); };

    for (const r of all.filter(r => r.tag === 'INDI')) {
      const names = r.kids.filter(k => k.tag === 'NAME');
      const married = names.slice(1).find(n => /married/i.test(val(n, 'TYPE')));
      const first = name(names[0]);
      const other = married ? name(married).surname : val(names[0], '_MARNM');
      const data = { given: first.given, surname: other || first.surname, maiden: other && other !== first.surname ? first.surname : '' };
      const sex = val(r, 'SEX').toLowerCase();
      if (sex === 'm' || sex === 'f') data.sex = sex;
      const birth = kid(r, 'BIRT') || kid(r, 'CHR') || kid(r, 'BAPM'), death = kid(r, 'DEAT') || kid(r, 'BURI');
      if (birth) { data.birth = fromDate(val(birth, 'DATE')); data.birthPlace = val(birth, 'PLAC'); }
      if (death) { data.death = fromDate(val(death, 'DATE')); data.deathPlace = val(death, 'PLAC'); data.deceased = true; }
      data.notes = r.kids.filter(k => k.tag === 'NOTE').map(textOf).filter(Boolean).join('\n');
      data.sources = r.kids.filter(k => k.tag === 'SOUR').map(textOf).filter(Boolean).join('\n');
      const p = FT.addPerson(t, data);
      people.set(r.id, p.id);
      for (const f of r.kids.filter(k => k.tag === 'FAMC')) pedigree.set(r.id + f.value.trim(), val(f, 'PEDI').toLowerCase());
    }

    const kindFrom = s => /adopt/.test(s) ? 'adoptive' : /foster/.test(s) ? 'foster' : /step/.test(s) ? 'step' : 'birth';
    const born = new Set();
    let skipped = 0, relabelled = 0;
    for (const r of all.filter(r => r.tag === 'FAM')) {
      const partners = r.kids.filter(k => k.tag === 'HUSB' || k.tag === 'WIFE').map(k => people.get(k.value.trim())).filter(Boolean).slice(0, 2);
      const u = FT.newUnion(t, [...new Set(partners)], []);
      const date = val(kid(r, 'MARR'), 'DATE');
      if (date) u.date = fromDate(date);
      for (const c of r.kids.filter(k => k.tag === 'CHIL')) {
        const ref = c.value.trim(), id = people.get(ref);
        if (!id || u.partners.includes(id)) { skipped++; continue; }
        // refuse loops, which would break the tree
        if (u.partners.some(p => FT.ancestors(t, p).has(id))) { skipped++; continue; }
        let kind = kindFrom(pedigree.get(ref + r.id) || val(c, '_FREL') + ' ' + val(c, '_MREL'));
        if (kind === 'birth') {
          if (born.has(id)) { kind = 'adoptive'; relabelled++; } else born.add(id);
        }
        FT.link(u, id, kind);
      }
      if (u.partners.length + u.children.length < 2) delete t.unions[u.id];
    }
    if (skipped) notes.push(`${skipped} family link${skipped === 1 ? ' was' : 's were'} skipped because it pointed nowhere or formed a loop.`);
    if (relabelled) notes.push(`${relabelled} ${relabelled === 1 ? 'person had' : 'people had'} two sets of parents not marked as adoptive or step; the second set is shown as adoptive.`);
    if (!people.size) throw new Error('no people in the file');
    return { tree: t, notes };
  }

  /* Bytes to text. Old files may use ANSEL, which browsers cannot decode. */
  function decode(buffer) {
    const b = new Uint8Array(buffer);
    if (b[0] === 0xff && b[1] === 0xfe) return { text: new TextDecoder('utf-16le').decode(b) };
    if (b[0] === 0xfe && b[1] === 0xff) return { text: new TextDecoder('utf-16be').decode(b) };
    try { return { text: new TextDecoder('utf-8', { fatal: true }).decode(b) }; }
    catch (e) { return { text: new TextDecoder('windows-1252').decode(b), warning: 'The file was not in UTF-8, so check accented letters.' }; }
  }

  const api = { write, read, decode, toDate, fromDate };
  if (typeof module !== 'undefined') module.exports = api; else root.Gedcom = api;
})(this);
