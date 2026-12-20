/* ---------- world map (canvas) ---------- */
const ZOOMS = {
  world: ['Whole world', [-170, -48, 180, 75]], europe: ['Europe', [-12, 34, 45, 66]], east: ['Eastern Front', [12, 40, 52, 67]], west: ['Western Europe', [-8, 42, 18, 59]],
  med: ['Mediterranean and North Africa', [-10, 26, 40, 48]], atl: ['Atlantic', [-82, 2, 20, 68]], pac: ['Pacific', [95, -25, 210, 50]], china: ['China, Burma and India', [75, 8, 135, 48]],
};
const STC = {ax: '--axl', occ: '--occ', part: '--occ', al: '--all', lib: '--lib', neu: '--land'};
const STN = {ax: 'Axis power', occ: 'Occupied by the Axis', part: 'Partly occupied', al: 'Allied', lib: 'Liberated', neu: 'Neutral or not at war'};
let COL = {};
function readCols() { for (const k of ['bg', 'ink', 'mute', 'land', 'line', 'sea', 'a', 'x', 'inc', 'red', 'sk', 'ex', 'camp', 'ship', 'front', 'hl', 'occ', 'axl', 'all', 'lib', 'cat4', 'neut', 'u', 'c']) COL[k] = css('--' + k) || '#888';
  // light-dark() values are resolved through a probe element
  const p = document.createElement('i'); document.body.append(p);
  for (const k of Object.keys(COL)) { p.style.color = `var(--${k})`; COL[k] = getComputedStyle(p).color; } p.remove(); }
function ctrlIndex() {
  if (D.ctl) return D.ctl;
  const by = {}; const changes = new Set([0]);
  for (const c of D.control.countries || []) for (const n of c.num || []) { (by[String(n).padStart(3, '0')] ??= []).push(...(c.st || []).map(s => { const a = d2t(s.a) ?? -9999, b = s.b ? d2t(s.b) : 1e9; changes.add(a); if (s.b) changes.add(b); return {a, b, s: s.s}; })); }
  // countries with no timeline: colour by side once they enter the war
  for (const c of D.countries) for (const n of c.num || []) { const k = String(n).padStart(3, '0'); if (by[k]) continue; const j = d2t(c.join); if (j == null) continue; changes.add(j);
    const sw = c.sw && d2t(c.sw.d); if (sw != null) changes.add(sw);
    by[k] = [{a: j, b: sw ?? 1e9, s: c.side === 'X' ? 'ax' : c.side === 'A' ? 'al' : 'neu'}].concat(sw != null ? [{a: sw, b: 1e9, s: c.sw.to === 'X' ? 'ax' : c.sw.to === 'A' ? 'al' : 'neu'}] : []); }
  const ch = [...changes].sort((a, b) => a - b);
  return D.ctl = {by, ch};
}
const stAt = (k, t) => { const L = D.ctl.by[k]; if (!L) return 'neu'; let s = 'neu'; for (const x of L) if (x.a <= t && t < x.b) s = x.s; return s; };
const sigAt = t => { const ch = D.ctl.ch; let i = 0; while (i < ch.length && ch[i] <= t) i++; return i; };
function frontAt(list, t) {
  if (!list || !list.length) return null; const ds = list.map(f => f._t ??= d2t(f.d));
  if (t < ds[0] || t > ds[ds.length - 1] + 20) return null;
  let i = 0; while (i < ds.length - 1 && ds[i + 1] <= t) i++;
  const A = list[i], B = list[i + 1]; const pa = A.line || A.poly;
  if (!B || !(B.line || B.poly) || (B.line || B.poly).length !== pa.length) return pa;
  const f = Math.max(0, Math.min(1, (t - ds[i]) / (ds[i + 1] - ds[i]))); const pb = B.line || B.poly;
  return pa.map((p, j) => [p[0] + (pb[j][0] - p[0]) * f, p[1] + (pb[j][1] - p[1]) * f]);
}
function polyAt(list, t) { if (!list || !list.length) return null; const ds = list.map(f => f._t ??= d2t(f.d)); if (t < ds[0]) return null; let i = 0; while (i < ds.length - 1 && ds[i + 1] <= t) i++; if (i === ds.length - 1 && t > ds[i] + 45) return null; return list[i].poly; }

class WorldMap {
  constructor(box, opt = {}) {
    this.box = box; this.opt = opt; this.t = opt.t ?? 0; this.hl = new Set(); this.vis = []; this.sel = null;
    box.classList.add('mapbox');
    box.innerHTML = `<canvas class="nopt"></canvas><canvas tabindex="0" aria-label="${esc(opt.label || 'Map of the war. Click a point for details.')}"></canvas><div class="mapbtn"><button data-z="1" aria-label="Zoom in" title="Zoom in">+</button><button data-z="-1" aria-label="Zoom out" title="Zoom out">−</button></div><div class="tipb" hidden></div>`;
    [this.cb, this.cv] = $$('canvas', box); this.tip = $('.tipb', box);
    this.feat = (D.featC ??= topojson.feature(D.world, D.world.objects.countries).features);
    this.borders = (D.bord ??= topojson.mesh(D.world, D.world.objects.countries, (a, b) => a !== b));
    this.proj = d3.geoNaturalEarth1(); this.k = d3.zoomIdentity;
    this.resize(); this.fit(opt.box || ZOOMS.world[1], 0);
    this.zoom = d3.zoom().scaleExtent([1, 60]).on('zoom', ev => { if (ev.sourceEvent) this.curBox = null; this.k = ev.transform; this.baseDirty = 1; this.draw(); });
    if (opt.noWheel) this.zoom.filter(ev => ev.type !== 'wheel' && !ev.button);
    d3.select(this.cv).call(this.zoom).on('dblclick.zoom', null);
    $$('.mapbtn button', box).forEach(b => b.onclick = () => d3.select(this.cv).transition().duration(300).call(this.zoom.scaleBy, b.dataset.z > 0 ? 1.6 : 1 / 1.6));
    this.cv.addEventListener('click', ev => { const h = this.hit(ev); if (h && this.opt.onPick) this.opt.onPick(h); });
    this.cv.addEventListener('pointermove', ev => { const h = this.hit(ev); this.cv.style.cursor = h ? 'pointer' : 'grab';
      if (h) { const r = this.cv.getBoundingClientRect(); placeTip(this.tip, this.box, ev.clientX - r.left, ev.clientY - r.top, tipHTML(h)); } else { const c = this.countryAt(ev); if (c && S.layers.terr) { const r = this.cv.getBoundingClientRect(); placeTip(this.tip, this.box, ev.clientX - r.left, ev.clientY - r.top, `<b>${esc(c.properties.name)}</b><br>${esc(STN[stAt(c.id, this.t)])}`); } else this.tip.hidden = true; } });
    this.cv.addEventListener('pointerleave', () => this.tip.hidden = true);
    this.ro = new ResizeObserver(() => { const w = this.W, h = this.H; this.resize(); if (Math.abs(w - this.W) > 1 || Math.abs(h - this.H) > 1) { if (this.curBox) { d3.select(this.cv).interrupt(); this.fit(this.curBox, 0); } } this.baseDirty = 1; this.draw(); }); this.ro.observe(box);
    this.onTheme = () => { readCols(); this.baseDirty = 1; this.draw(); }; document.addEventListener('theme', this.onTheme);
    this.onLayers = () => { this.baseDirty = 1; this.draw(); }; document.addEventListener('layers', this.onLayers);
  }
  destroy() { this.ro.disconnect(); document.removeEventListener('theme', this.onTheme); document.removeEventListener('layers', this.onLayers); }
  resize() { const r = this.box.getBoundingClientRect(); this.W = Math.max(200, r.width); this.H = Math.max(120, r.height); const dpr = this.dpr = Math.min(2, devicePixelRatio || 1);
    for (const c of [this.cb, this.cv]) { c.width = this.W * dpr; c.height = this.H * dpr; }
    this.proj.fitExtent([[0, 0], [this.W, this.H]], {type: 'Sphere'}); this.base = this.proj.scale(); this.bt = this.proj.translate(); }
  P(lo, la) { const p = this.proj([lo, la]); return p ? [this.k.applyX(p[0]), this.k.applyY(p[1])] : [-99, -99]; }
  boxT(b, pad = .04) { const [w, s, e, n] = b; /* longitudes may exceed 180 for Pacific boxes */ const pts = []; for (let i = 0; i <= 8; i++) { const lo = w + (e - w) * i / 8; pts.push(this.proj([lo, s]), this.proj([lo, n])); } for (let i = 0; i <= 8; i++) { const la = s + (n - s) * i / 8; pts.push(this.proj([w, la]), this.proj([e, la])); }
    const xs = pts.filter(Boolean).map(p => p[0]), ys = pts.filter(Boolean).map(p => p[1]); const x0 = Math.min(...xs), x1 = Math.max(...xs), y0 = Math.min(...ys), y1 = Math.max(...ys);
    const k = Math.max(1, Math.min(60, (1 - 2 * pad) * Math.min(this.W / (x1 - x0), this.H / (y1 - y0)))); return d3.zoomIdentity.translate(this.W / 2 - k * (x0 + x1) / 2, this.H / 2 - k * (y0 + y1) / 2).scale(k); }
  fit(b, dur = 600) { const rot = b[2] > 180 ? -(b[0] + b[2]) / 2 : b[2] - b[0] > 300 ? -10 : 0; if (rot !== (this.rot ?? 0)) { this.rot = rot; this.proj.rotate([rot, 0]); this.resize(); dur = 0; this.baseDirty = 1; }
    this.curBox = b; const T = this.boxT(b); if (!this.zoom || !dur) { this.k = T; if (this.zoom) d3.select(this.cv).property('__zoom', T); this.baseDirty = 1; this.draw(); return; } d3.select(this.cv).transition().duration(dur).call(this.zoom.transform, T); }
  setT(t) { this.t = t; const s = sigAt(t); if (s !== this.sig) { this.sig = s; this.baseDirty = 1; } this.draw(); }
  countryAt(ev) { const r = this.cv.getBoundingClientRect(); const p = this.proj.invert([this.k.invertX(ev.clientX - r.left), this.k.invertY(ev.clientY - r.top)]); if (!p) return null; return this.feat.find(f => d3.geoContains(f, p)); }
  drawBase() {
    const c = this.cb.getContext('2d'), dpr = this.dpr; c.setTransform(dpr, 0, 0, dpr, 0, 0); c.clearRect(0, 0, this.W, this.H);
    c.save(); c.translate(this.k.x, this.k.y); c.scale(this.k.k, this.k.k);
    const path = d3.geoPath(this.proj, c); const lw = 1 / this.k.k;
    c.beginPath(); path({type: 'Sphere'}); c.fillStyle = COL.sea; c.fill();
    c.beginPath(); path(d3.geoGraticule10()); c.strokeStyle = COL.line; c.globalAlpha = .35; c.lineWidth = .5 * lw; c.stroke(); c.globalAlpha = 1;
    const t = this.t;
    for (const f of this.feat) { const st = S.layers.terr ? stAt(f.id, t) : 'neu'; c.beginPath(); path(f); c.fillStyle = st === 'neu' ? COL.land : COL[STC[st].slice(2)] || COL.land; c.fill(); }
    c.beginPath(); path(this.borders); c.strokeStyle = COL.line; c.lineWidth = .7 * lw; c.stroke();
    c.restore(); this.baseDirty = 0;
  }
  draw() {
    if (this.raf) return; this.raf = requestAnimationFrame(() => { this.raf = 0; this.paint(); });
  }
  paint() {
    if (this.baseDirty) this.drawBase();
    const c = this.cv.getContext('2d'), dpr = this.dpr, t = this.t, L = S.layers; c.setTransform(dpr, 0, 0, dpr, 0, 0); c.clearRect(0, 0, this.W, this.H);
    const z = Math.max(.8, Math.min(2.4, Math.sqrt(this.k.k) * .9)) * Math.min(1.25, this.W / 900 + .45);
    this.vis = [];
    const ln = pts => { c.beginPath(); let pen = 0; for (const [lo, la] of pts) { const [x, y] = this.P(lo, la); pen ? c.lineTo(x, y) : c.moveTo(x, y); pen = 1; } };
    // Axis-held areas (partial occupation: USSR, China, the Pacific)
    if (L.terr && D.control) {
      c.fillStyle = COL.occ; c.strokeStyle = COL.front;
      for (const key of ['axisEurope', 'japan']) { const poly = polyAt(D.control[key], t); if (!poly) continue; ln(poly); c.closePath(); c.globalAlpha = .45; c.fill(); c.globalAlpha = .8; c.lineWidth = 1; c.setLineDash([2, 3]); c.stroke(); c.setLineDash([]); c.globalAlpha = 1; }
    }
    if (L.front && D.FR) drawFrontsCanvas(c, (lo, la) => this.P(lo, la), t);
    else if (L.front && D.control?.fronts) {
      c.strokeStyle = COL.front; c.lineWidth = 2.4; c.lineJoin = c.lineCap = 'round';
      for (const [k, list] of Object.entries(D.control.fronts)) { const pts = frontAt(list, t); if (!pts) continue; ln(pts); c.setLineDash([7, 4]); c.globalAlpha = .9; c.stroke(); c.setLineDash([]); c.globalAlpha = 1; }
    }
    // camps
    if (L.camp && D.camps) for (const p of D.camps) { if (p.t0 == null || p.t0 > t || (p.t1 != null && p.t1 < t) || (p.t1 == null && t > TEND)) continue; if (!(p.k === 'E' || (p.k === 'C' && !p.dg) || this.k.k > 6)) continue;
      const [x, y] = this.P(p.lo, p.la); if (x < -10 || y < -10 || x > this.W + 10 || y > this.H + 10) continue; const r = (p.k === 'E' ? 4.2 : p.k === 'C' ? 3 : 1.6) * z;
      c.fillStyle = COL.camp; c.globalAlpha = p.k === 'E' ? .95 : p.dg ? .3 : .7; c.fillRect(x - r, y - r, 2 * r, 2 * r); c.globalAlpha = 1; this.vis.push({x, y, r: r + 3, o: p, ty: 'camp'}); }
    // ships sunk in the last three weeks
    if (L.ship && D.S) { const lo = t - 21; let i = d3.bisector(s => s.t0).left(D.S, lo);
      for (; i < D.S.length && D.S[i].t0 <= t; i++) { const s = D.S[i]; if (s.la == null || (S.th && s.th !== S.th)) continue; const [x, y] = this.P(s.lo, s.la); if (x < -5 || y < -5 || x > this.W + 5 || y > this.H + 5) continue;
        const age = (t - s.t0) / 21, r = (1.6 + Math.min(3, Math.sqrt((s.grt || 500) / 2000))) * z; c.globalAlpha = (1 - age * .75) * (S.layers.sure && s.ap ? .35 : 1);
        c.fillStyle = COL.ship; c.beginPath(); c.moveTo(x, y + r); c.lineTo(x - r, y - r * .7); c.lineTo(x + r, y - r * .7); c.closePath(); c.fill(); this.vis.push({x, y, r: r + 2, o: s, ty: 'ship'}); }
      c.globalAlpha = 1; }
    // convoys at sea
    if (L.ship && D.CV) { c.setLineDash([3, 3]); c.lineWidth = 1.6; for (const cv of D.CV) { if (cv.t0 > t || cv.t1 < t) continue; ln(cv.pts); c.strokeStyle = cv.side === 'X' ? COL.x : COL.ship; c.globalAlpha = .7; c.stroke(); const [lo, la] = cv.pts[Math.floor(cv.pts.length * Math.min(.99, (t - cv.t0) / Math.max(1, cv.t1 - cv.t0)))]; const [x, y] = this.P(lo, la); this.vis.push({x, y, r: 6, o: cv, ty: 'convoy'}); c.globalAlpha = 1; c.beginPath(); c.arc(x, y, 3.5, 0, 7); c.fillStyle = COL.ship; c.fill(); } c.setLineDash([]); c.globalAlpha = 1; }
    // armies on the move: trail of the last 60 days and current position
    if (L.move && D.MV) { const mb = []; c.font = `600 ${Math.round(10 * Math.min(1.3, z))}px "Libre Franklin",sans-serif`;
      for (const f of D.MV) { const small = /corps|division/.test(f.kind); if (small && this.k.k < 3) continue; const p = mvAt(f, t); if (!p) continue; if (S.th && f.th && f.th !== S.th) continue;
        const col = f.side === 'X' ? COL.x : COL.a; const tr = f.st.filter(s => s.t > t - 60 && s.t < t).map(s => [s.lo, s.la]); tr.push([p.lo, p.la]);
        if (tr.length > 1) { ln(tr); c.strokeStyle = col; c.globalAlpha = .55; c.lineWidth = 1.6; c.setLineDash([]); c.stroke(); }
        const [x, y] = this.P(p.lo, p.la); if (x < -10 || y < -10 || x > this.W + 10 || y > this.H + 10) continue;
        const big = /group|front|fleet/i.test(f.kind), w = (big ? 5.5 : small ? 3.2 : 4.2) * Math.min(z, 1.4), h = w * .66; c.globalAlpha = .95; c.fillStyle = COL.bg; c.fillRect(x - w, y - h, 2 * w, 2 * h); c.strokeStyle = col; c.lineWidth = big ? 2 : 1.4; c.strokeRect(x - w, y - h, 2 * w, 2 * h);
        c.beginPath(); c.moveTo(x - w, y - h); c.lineTo(x + w, y + h); c.moveTo(x + w, y - h); c.lineTo(x - w, y + h); c.stroke(); c.globalAlpha = 1;
        const tw = c.measureText(f.ab).width, bx = [x + w + 3, y - 6, tw, 12]; if ((this.k.k > 2.5 || big) && !mb.some(b => bx[0] < b[0] + b[2] && b[0] < bx[0] + bx[2] && bx[1] < b[1] + b[3] && b[1] < bx[1] + bx[3])) { mb.push(bx); c.fillStyle = col; c.strokeStyle = COL.bg; c.lineWidth = 3; c.strokeText(f.ab, x + w + 3, y + 4); c.fillText(f.ab, x + w + 3, y + 4); }
        this.vis.push({x, y, r: w + 2, o: f, ty: 'move', p}); } }
    // events: under way now, or ended within the last 30 days
    const live = [];
    for (const e of D.E) { if (e.t0 == null || e.la == null) continue; if (e.t0 > t) break; const end = e.t1 ?? e.t0; if (end < t - 30) continue; if (!evOK(e)) continue;
      const atr = e.k === 'M'; if (atr ? !L.atr : !L.ev) continue; live.push(e); }
    live.sort((a, b) => sizeOf(b) - sizeOf(a));
    for (const e of live) { const [x, y] = this.P(e.lo, e.la); if (x < -20 || y < -20 || x > this.W + 20 || y > this.H + 20) continue; const end = e.t1 ?? e.t0, now = t <= end;
      const r = rad(e) * z; c.globalAlpha = now ? .9 : .25 + .45 * (1 - (t - end) / 30); if (S.layers.sure && e.ap) c.globalAlpha *= .4;
      c.beginPath(); c.arc(x, y, r, 0, 7); c.fillStyle = e.b && !now ? winColRGB(e.b.w) : COL[(KCOLV[e.k] || '--red').slice(2)]; c.fill();
      c.lineWidth = 1; c.strokeStyle = COL.bg; c.stroke();
      if (e.b) { c.beginPath(); c.arc(x, y, r + 2.5, 0, 7); c.lineWidth = 1.6; c.strokeStyle = now ? COL.ink : winColRGB(e.b.w); c.stroke(); }
      c.globalAlpha = 1; this.vis.push({x, y, r: r + 3, o: e, ty: 'ev'}); }
    // highlights and labels
    const fs = Math.round(Math.max(11, Math.min(14, 12 * this.W / 900)));
    c.font = `700 ${fs}px "Libre Franklin",sans-serif`; c.lineJoin = 'round';
    const labels = []; const lab = (txt, x, y, r) => { const w = c.measureText(txt).width; const bx = [x + r + 3, y - fs / 2, w, fs]; if (labels.some(b => bx[0] < b[0] + b[2] && b[0] < bx[0] + bx[2] && bx[1] < b[1] + b[3] && b[1] < bx[1] + bx[3])) return; labels.push(bx);
      c.strokeStyle = COL.bg; c.lineWidth = 3.5; c.strokeText(txt, bx[0], y + fs / 2 - 2); c.fillStyle = COL.ink; c.fillText(txt, bx[0], y + fs / 2 - 2); };
    for (const v of this.vis) { if (v.ty === 'ev' && this.hl.has(v.o.b?.id || v.o.q)) { c.beginPath(); c.arc(v.x, v.y, v.r + 4, 0, 7); c.strokeStyle = COL.hl; c.lineWidth = 3; c.stroke(); } }
    if (this.sel) { const v = this.vis.find(v => v.o === this.sel); if (v) { c.beginPath(); c.arc(v.x, v.y, v.r + 5, 0, 7); c.strokeStyle = COL.hl; c.lineWidth = 3; c.stroke(); } }
    const lv = this.vis.filter(v => v.ty === 'ev' && (v.o.b || this.hl.has(v.o.q)) && t <= (v.o.t1 ?? v.o.t0) + 10).sort((a, b) => sizeOf(b.o) - sizeOf(a.o)).slice(0, 14);
    for (const v of lv) lab(shortName(v.o.n), v.x, v.y, v.r);
    if (this.opt.after) this.opt.after(c, this);
  }
  hit(ev) { const r = this.cv.getBoundingClientRect(), x = ev.clientX - r.left, y = ev.clientY - r.top; let best = null, bd = 1e9;
    for (const v of this.vis) { const d = Math.hypot(v.x - x, v.y - y); if (d < Math.max(8, v.r) && d < bd) { bd = d; best = v; } } return best; }
  snapshot(title) { const c = document.createElement('canvas'); c.width = this.cv.width; c.height = this.cv.height + 60 * this.dpr; const g = c.getContext('2d');
    g.fillStyle = COL.bg; g.fillRect(0, 0, c.width, c.height); g.drawImage(this.cb, 0, 60 * this.dpr); g.drawImage(this.cv, 0, 60 * this.dpr);
    g.scale(this.dpr, this.dpr); g.fillStyle = COL.ink; g.font = '800 24px "Libre Franklin",sans-serif'; g.fillText(title, 14, 34); g.font = '13px "Libre Franklin",sans-serif'; g.fillStyle = COL.mute; g.fillText('parthpatelc34.github.io/ww2', 14, 52); return c; }
}
const winColRGB = w => w === 'A' ? COL.a : w === 'X' ? COL.x : COL.inc;
const totLoss = b => { if (!b) return null; const one = L => L ? (hi(L.t) ?? ((hi(L.k) || 0) + (hi(L.w) || 0) + (hi(L.m) || 0) + (hi(L.c) || 0))) : 0; const v = one(b.losA) + one(b.losX); return v || null; };
const sizeOf = e => e.b ? (totLoss(e.b) || 2e4) : (e.dead || (e.k === 'O' ? 3000 : 400));
const rad = e => { const long = (e.t1 ?? e.t0) - e.t0 > 150; return Math.max(e.b ? 4 : 2.6, Math.min(long ? 7 : 15, Math.sqrt(sizeOf(e)) / (e.b ? 40 : 18))); };
const shortName = n => String(n).replace(/^(Battle|Siege|Battles|Attack|Bombing|Invasion|Raid|Liberation|Fall|Defence|Defense) (of|on|at) (the )?/i, '').replace(/^Operation /, 'Op. ');
function tipHTML(v) { const o = v.o;
  if (v.ty === 'ship') return `<b>${esc(o.n)}</b><br>${esc(o.f || '')}${o.grt ? ', ' + fmt(o.grt) + ' GRT' : ''}<br>${esc(CAUSE[o.c] || '')} ${esc(dshort(o.t0))}${o.by ? '<br>by ' + esc(o.by) : ''}`;
  if (v.ty === 'convoy') return `<b>${esc(o.n)}</b><br>${esc(o.route || '')}${o.sunk != null ? '<br>' + o.sunk + ' ships sunk' : ''}`;
  if (v.ty === 'move') return `<b>${esc(o.n)}</b><br>${esc(dstr(v.p.t))}: ${esc(v.p.note || '')}`;
  if (v.ty === 'camp') return `<b>${esc(o.n)}</b><br>${esc(CAMPK[o.k])}${o.dead ? '<br>' + fmt(o.dead) + ' dead' : ''}`;
  return `<b>${esc(o.n)}</b><br>${esc(dRange(o.t0, o.t1))}${o.b ? '<br>' + esc(WIN[o.b.w] || '') : '<br>' + esc(KIND[o.k] || '')}`; }

/* ---------- histogram scrubber ---------- */
function makeHist(cv, opt) {
  const ctx = cv.getContext('2d'); const NW = Math.ceil((TEND + 1) / 7);
  const bins = Array.from({length: NW}, () => [0, 0, 0]);
  const fill = () => { bins.forEach(b => b.fill(0)); for (const e of D.E) if (e.t0 != null && e.t0 >= 0 && evOK(e)) bins[Math.min(NW - 1, e.t0 / 7 | 0)][e.k === 'M' ? 1 : 0]++; if (D.S) for (const s of D.S) if (s.t0 >= 0 && s.t0 <= TEND && (!S.th || s.th === S.th)) bins[s.t0 / 7 | 0][2] += .5; };
  fill();
  let W, H; const size = () => { const r = cv.getBoundingClientRect(); W = r.width; H = r.height; const d = Math.min(2, devicePixelRatio); cv.width = W * d; cv.height = H * d; ctx.setTransform(d, 0, 0, d, 0, 0); };
  const draw = t => { if (!W) size(); ctx.clearRect(0, 0, W, H); const mx = Math.max(4, d3.quantile(bins.map(b => b[0] + b[1] + b[2]).sort(d3.ascending), .99)); const bw = W / NW, hh = H - 16;
    const cols = [COL.red, COL.camp, COL.ship];
    for (let i = 0; i < NW; i++) { let y = hh; for (let j = 0; j < 3; j++) { const h = Math.min(hh, bins[i][j] / mx * hh); if (!h) continue; ctx.fillStyle = cols[j]; ctx.globalAlpha = i * 7 <= t ? .9 : .35; ctx.fillRect(i * bw, y - h, Math.max(1, bw - .3), h); y -= h; } }
    ctx.globalAlpha = 1; ctx.fillStyle = COL.mute; ctx.font = '600 11px "Libre Franklin",sans-serif';
    for (let y = 1938; y <= 1945; y++) { const x = d2t(y + '-01-01') / 7 * bw; ctx.fillRect(x, hh, 1, 4); ctx.fillText(String(y), x + 3, H - 2); }
    const x = t / 7 * bw; ctx.fillStyle = COL.ink; ctx.fillRect(x - 1, 0, 2, hh); ctx.beginPath(); ctx.arc(x, 4, 4, 0, 7); ctx.fill();
    cv.setAttribute('aria-valuenow', t); cv.setAttribute('aria-valuetext', dstr(t)); };
  const at = ev => { const r = cv.getBoundingClientRect(); return Math.max(0, Math.min(TEND, Math.round((ev.clientX - r.left) / r.width * NW * 7))); };
  let drag = false;
  cv.addEventListener('pointerdown', ev => { drag = true; cv.setPointerCapture(ev.pointerId); opt.onT(at(ev)); });
  cv.addEventListener('pointermove', ev => { if (drag) opt.onT(at(ev)); });
  cv.addEventListener('pointerup', () => drag = false);
  cv.addEventListener('keydown', ev => { const st = {ArrowLeft: -7, ArrowRight: 7, PageUp: -30, PageDown: 30, Home: -1e5, End: 1e5}[ev.key]; if (st) { ev.preventDefault(); opt.onT(Math.max(0, Math.min(TEND, S.t + st))); } });
  return {draw, size, fill};
}

/* ---------- the war, day by day ---------- */
let WAR = null, WARC = null;
function warSetT(t) { S.t = Math.max(0, Math.min(TEND, t)); if (WARC) WARC(S.t); }
VIEWS.war = async function (M, arg) {
  M.innerHTML = `<section class="band" id="stage"><div class="wrap stage">
  <div class="mapcol">
    <div class="dhead"><div class="date" id="date">7 July 1937<small>Loading…</small></div>
    <div class="ctl mctl"><button id="play" aria-pressed="false">Play</button>
      <select id="zoom" aria-label="Map area">${Object.entries(ZOOMS).map(([k, [n]]) => `<option value="${k}">${esc(n)}</option>`).join('')}<option value="auto">Follow the fighting</option></select>
      <select id="speed" aria-label="Speed"><option value="1">1 day/sec</option><option value="7">1 week/sec</option><option value="30" selected>1 month/sec</option><option value="120">4 months/sec</option></select>
      <button id="snapmap" class="m0 snapb">Copy map as image</button></div></div>
    <div class="intro" id="intro" hidden role="dialog" aria-labelledby="introh"><h3 id="introh">Welcome</h3><ol><li><b>Press Play</b> to watch the war unfold, or drag along the chart under the map.</li><li><b>Click any dot</b> for what happened there; rings mark the principal battles, triangles ships sunk, squares the camps.</li><li><b>Shading</b> shows who held what; dashed red lines are the fronts.</li></ol><p><button id="introgo">Start playing</button> <a href="#stories">Read a story</a> <button class="lnkb" id="introx">Close</button></p></div>
    <div id="map"></div>
    <canvas id="hist" tabindex="0" role="slider" aria-label="Date. Bars show events per week; click or drag to move in time" aria-valuemin="0" aria-valuemax="${TEND}"></canvas>
    <p class="m-sub fs-s note">Drag along this chart to move through the war; each bar is one week: <span class="cneg">battles and operations</span>, <span style="color:var(--camp)">massacres</span>, <span style="color:var(--ship)">ships sunk</span>.</p>
    <div class="keys"><span><i class="bg-red"></i>Battle or operation</span><span><i style="background:var(--camp)"></i>Massacre, camp</span><span><i style="background:var(--ship)"></i>Ship sunk</span><span><i class="ring ring-ink"></i>Principal battle</span><span><i style="background:var(--axl);border-radius:2px"></i>Axis</span><span><i style="background:var(--occ);border-radius:2px"></i>Axis-occupied</span><span><i style="background:var(--all);border-radius:2px"></i>Allied</span><span><i class="swatch-line"></i>Front line</span></div>
  </div>
  <aside><div class="panel" id="detail" hidden></div>
    <div class="panel" id="tourp"><h3>Guided tour <span class="fw4 note" id="tourn"></span></h3><p class="m-sub fs-m" id="tourtx" aria-live="polite">Twenty-five stops through the war, from the Marco Polo Bridge to Tokyo Bay.</p><div class="ctl"><button id="tprev">Back</button><button id="tnext">Start the tour</button></div></div>
    <div class="panel"><h3 id="wkh">This week</h3><ul class="ticker" id="ticker"></ul></div>
    <div class="panel" id="newsp"><h3>The day's news</h3><ul class="ticker chron" id="news"></ul></div>
    <div class="panel" id="statp"><h3>The state of the war</h3><div id="stat"></div></div>
    <div class="panel" id="otd"><h3>On this day</h3><div id="otdb" class="fs-s"></div></div>
  </aside></div></section>`;
  readCols(); ctrlIndex();
  loadShips().then(() => { WAR?.draw(); H.fill(); H.draw(S.t); });
  loadCamps().then(() => WAR?.draw());
  loadMoves().then(() => WAR?.draw()); loadConvoys().then(() => WAR?.draw()); loadFronts().then(() => WAR?.draw());
  todayHTML().then(h => { const el = $('#otdb'); if (el) el.innerHTML = h; }).catch(() => $('#otd')?.remove());
  const chronP = loadChron().catch(() => []);
  const stP = loadStories();
  const map = WAR = new WorldMap($('#map'), {box: ZOOMS.world[1], onPick: v => pick(v), label: 'Map of the war. Click a point for details; arrow keys step a week; space plays.'});
  cleanup.push(() => { map.destroy(); WAR = null; stop(); });
  const H = makeHist($('#hist'), {onT: t => { stop(); setT(t); }});
  const ro = new ResizeObserver(() => { H.size(); H.draw(S.t); }); ro.observe($('#hist')); cleanup.push(() => ro.disconnect());
  let playing = false, last = 0, raf = 0, zoomSel = 'world', autoBox = null;
  const tick = now => { if (!playing) return; const dt = Math.min(.1, (now - (last || now)) / 1000); last = now; const sp = +$('#speed').value; const nt = S.t + dt * sp; if (nt >= TEND) { setT(TEND); stop(); return; } S.tf = nt; setT(nt, true); raf = requestAnimationFrame(tick); };
  function play() { playing = true; last = 0; $('#play').textContent = 'Pause'; $('#play').setAttribute('aria-pressed', 'true'); if (S.t >= TEND) setT(0); raf = requestAnimationFrame(tick); }
  function stop() { playing = false; cancelAnimationFrame(raf); const b = $('#play'); if (b) { b.textContent = 'Play'; b.setAttribute('aria-pressed', 'false'); } }
  $('#play').onclick = () => playing ? stop() : play();
  $('#zoom').onchange = e => { zoomSel = e.target.value; if (zoomSel !== 'auto') map.fit(ZOOMS[zoomSel][1]); else autoFollow(true); };
  $('#snapmap').onclick = () => { const c = map.snapshot('The Second World War, ' + dstr(S.t | 0)); c.toBlob(async b => { try { await navigator.clipboard.write([new ClipboardItem({'image/png': b})]); $('#snapmap').textContent = 'Copied'; } catch (e) { const a = document.createElement('a'); a.href = URL.createObjectURL(b); a.download = 'ww2-' + tISO(S.t | 0) + '.png'; a.click(); $('#snapmap').textContent = 'Downloaded'; } setTimeout(() => $('#snapmap').textContent = 'Copy map as image', 1600); }); };
  $('#map canvas:last-of-type').addEventListener('keydown', ev => { if (ev.key === ' ') { ev.preventDefault(); playing ? stop() : play(); } else if (ev.key === 'ArrowRight' || ev.key === 'ArrowLeft') { ev.preventDefault(); stop(); setT(S.t + (ev.key === 'ArrowRight' ? 7 : -7)); } });
  function autoFollow(force) { // fit the theater with the most fighting this month
    const t = S.t, cnt = {}; for (const e of D.E) { if (e.t0 == null || e.t0 > t) continue; if ((e.t1 ?? e.t0) < t - 30) continue; cnt[e.th] = (cnt[e.th] || 0) + sizeOf(e); }
    const top = Object.entries(cnt).sort((a, b) => b[1] - a[1])[0]?.[0]; const z = {W: 'west', E: 'east', M: 'med', A: 'atl', G: 'europe', P: 'pac', C: 'china', B: 'china'}[top] || 'world';
    if (force || z !== autoBox) { autoBox = z; map.fit(ZOOMS[z][1], 900); } }
  let lastUI = -1;
  function setT(t, fromPlay) {
    t = Math.max(0, Math.min(TEND, t)); S.t = t; const ti = Math.floor(t);
    map.setT(t); H.draw(t);
    if (ti === lastUI && fromPlay) return; lastUI = ti;
    if (zoomSel === 'auto' && ti % 14 === 0) autoFollow();
    const dd = tDate(ti); const day = ti + 1;
    const live = D.E.filter(e => e.t0 != null && e.t0 <= ti && (e.t1 ?? e.t0) >= ti && evOK(e));
    const big = live.filter(e => e.b).sort((a, b) => sizeOf(b) - sizeOf(a)).slice(0, 3).map(e => shortName(e.n));
    $('#date').innerHTML = `${dd.getUTCDate()} ${MONTHS[dd.getUTCMonth()]} ${dd.getUTCFullYear()}<small>Day ${day.toLocaleString()} of the war${big.length ? ' · ' + esc(big.join(', ')) : ''}</small>`;
    if (!fromPlay || ti % 3 === 0) updateSide(ti);
    if (!fromPlay) history.replaceState(null, '', '#war/' + tISO(ti));
  }
  WARC = setT; cleanup.push(() => WARC = null);
  function updateSide(t) {
    const wk = D.E.filter(e => e.t0 != null && e.t0 <= t && e.t0 > t - 7 && evOK(e)).sort((a, b) => (b.b ? 1 : 0) - (a.b ? 1 : 0) || sizeOf(b) - sizeOf(a)).slice(0, 12);
    const on = D.B.filter(b => b.t0 <= t - 7 && b.t1 >= t && bOK(b)).sort((a, b) => (a.t1 - a.t0) - (b.t1 - b.t0));
    const sh = D.S ? D.S.filter(s => s.t0 <= t && s.t0 > t - 7 && (!S.th || s.th === S.th)) : [];
    $('#wkh').textContent = `The week to ${dstr(t, {short: true})}`;
    const li = e => `<li data-q="${esc(e.q)}"><i style="background:${e.b ? winCol(e.b.w) : `var(${KCOLV[e.k] || '--red'})`}"></i><span>${esc(e.n)}${e.b ? ' <small>principal battle</small>' : ''}</span><b>${esc(dshort(e.t0).replace(/ \d{4}$/, ''))}</b></li>`;
    $('#ticker').innerHTML = (wk.length ? wk.map(li).join('') : '<li class="nocur"><i></i><span class="note">Nothing new recorded this week.</span><b></b></li>')
      + (sh.length ? `<li data-ships="1"><i style="background:var(--ship)"></i><span>${sh.length} ship${sh.length > 1 ? 's' : ''} sunk, ${fmt(sum(sh, s => s.grt))} GRT <small>incl. ${esc(sh.slice().sort((a, b) => (b.grt || 0) - (a.grt || 0))[0].n)}</small></span><b></b></li>` : '')
      + (on.length ? `<li class="nocur h"><span class="note fw6" style="grid-column:1/-1">Still under way: ${on.slice(0, 10).map(b => `<a href="#battle/${b.id}">${esc(shortName(b.n))}</a>`).join(', ')}${on.length > 10 ? ` and ${on.length - 10} more` : ''}</span></li>` : '');
    $$('#ticker li[data-q]').forEach(li => li.onclick = () => { const e = D.EI[li.dataset.q]; pick({o: e, ty: 'ev'}); });
    $$('#ticker li[data-ships]').forEach(li => li.onclick = () => go('navy'));
    chronP.then(ch => { if (!ch.length) { $('#newsp').hidden = true; return; } const i = d3.bisector(c => c.t).left(ch, t - 3); const near = []; for (let j = i; j < ch.length && ch[j].t <= t; j++) near.push(ch[j]);
      const show = near.length ? near.slice(-6) : ch.slice(Math.max(0, i - 2), i).filter(c => c.t > t - 30);
      $('#news').innerHTML = show.length ? show.reverse().map(c => `<li class="nocur"><span><b>${esc(dshort(c.t))}</b><br>${esc(c.x)}</span></li>`).join('') : '<li class="nocur"><span class="note">Nothing in the chronology for these days.</span></li>'; });
    // state of the war
    const atWar = D.countries.filter(c => { const j = d2t(c.join); return j != null && j <= t && c.side !== 'N' && (!c.end || d2t(c.end) >= t); });
    const ax = atWar.filter(c => (c.sw && d2t(c.sw.d) <= t ? c.sw.to : c.side) === 'X').length, al = atWar.length - ax;
    const doneB = D.B.filter(b => b.t1 < t);
    const lossA = sum(doneB, b => hi(b.losA?.t) ?? hi(b.losA?.k)), lossX = sum(doneB, b => hi(b.losX?.t) ?? hi(b.losX?.k));
    const sunk = D.S ? D.S.filter(s => s.t0 <= t) : [];
    $('#stat').innerHTML = `<dl><dt>Allied nations at war</dt><dd>${al}</dd><dt>Axis nations at war</dt><dd>${ax}</dd><dt>Principal battles fought</dt><dd>${doneB.length} of ${D.B.length}</dd><dt>Their losses so far</dt><dd><span class="cu">${fmt(lossA)} Allied</span> · <span class="cc">${fmt(lossX)} Axis</span></dd>${D.S ? `<dt>Ships sunk so far</dt><dd>${fmt(sunk.length)} · ${fmtM(sum(sunk, s => s.grt))} GRT</dd>` : ''}</dl><p class="note">Losses are the killed, wounded, missing and captured in the principal battles only; see <a href="#losses">Losses</a> for whole-war totals.</p>`;
  }
  function pick(v) { if (!v) return; map.sel = v.o; map.draw(); const el = $('#detail'); el.hidden = false; el.innerHTML = detailHTML(v); el.scrollIntoView({block: 'nearest', behavior: 'smooth'}); $('#dclose', el)?.addEventListener('click', () => { el.hidden = true; map.sel = null; map.draw(); }); }
  // guided tour
  stP.then(st => { const T = st.tour || []; let i = -1; $('#tourn').textContent = T.length ? `(${T.length} stops)` : '';
    const show = () => { const s = T[i]; stop(); $('#tourtx').innerHTML = `<b>${i + 1}. ${esc(dstr(d2t(s.d)))}</b><br>${esc(s.txt)}`; setT(d2t(s.d)); if (s.box) { zoomSel = 'custom'; map.fit(s.box, 900); } map.hl = markKeys(s.mark); map.draw(); $('#tnext').textContent = i < T.length - 1 ? 'Next stop' : 'Finish'; $('#tprev').hidden = i <= 0; };
    $('#tprev').hidden = true; $('#tnext').onclick = () => { if (i >= T.length - 1) { i = -1; map.hl = new Set(); map.fit(ZOOMS.world[1]); $('#tnext').textContent = 'Start the tour'; $('#tprev').hidden = true; return; } i++; show(); };
    $('#tprev').onclick = () => { if (i > 0) { i--; show(); } }; });
  // intro
  try { if (!localStorage.getItem('ww2-intro')) { $('#intro').hidden = false; } } catch (e) {}
  const closeIntro = () => { $('#intro').hidden = true; try { localStorage.setItem('ww2-intro', '1'); } catch (e) {} };
  $('#introx').onclick = closeIntro; $('#introgo').onclick = () => { closeIntro(); play(); };
  VIEWS.war.update = a => { const t = d2t(a); if (t != null) { stop(); setT(t); } };
  VIEWS.war.refilter = () => { H.fill(); setT(S.t); map.draw(); };
  setT(d2t(arg) ?? (S.t || d2t('1939-09-01')));
  const onkey = ev => { if (ev.target.closest('input,select,textarea')) return; if (ev.key === ' ' && document.activeElement === document.body) { ev.preventDefault(); playing ? stop() : play(); } };
  document.addEventListener('keydown', onkey); cleanup.push(() => document.removeEventListener('keydown', onkey));
};
function detailHTML(v) {
  const o = v.o, x = '<button class="lnkb" id="dclose" style="float:right">Close</button>';
  if (v.ty === 'ship') return `${x}<h3>${esc(o.n)}</h3><p class="note">${esc(o.f || '')} · ${esc(CAUSE[o.c] || '')} · ${esc(dstr(o.t0))}</p><p class="fs-m">${esc(o.desc || '')}</p><p><a href="#ship/${o.i}">Open this ship's page</a></p>`;
  if (v.ty === 'convoy') return `${x}<h3>${esc(o.n)}</h3><p class="note">${esc(o.route || '')} · ${esc(dRange(o.t0, o.t1))}</p><p class="fs-m">${esc(o.txt || '')}</p><p><a href="#convoys/${esc(o.id)}">Open the convoys page</a></p>`;
  if (v.ty === 'move') return `${x}<h3>${esc(o.n)}</h3><p class="note">${esc(o.kind)} · ${esc(cName(o.c))}</p><p class="fs-m"><b>${esc(dstr(v.p.t))}</b>: ${esc(v.p.note || '')}</p>${(o.cmd || []).length ? `<p class="note">Commanded by ${o.cmd.map(m => esc(m.n)).join(', ')}</p>` : ''}<p><a href="#force/${esc(o.id)}">Follow this force's route</a></p>`;
  if (v.ty === 'camp') return `${x}<h3>${esc(o.n)}</h3><p class="note">${esc(CAMPK[o.k])} · ${esc(dRange(o.t0, o.t1, {month: true}))}</p><p class="fs-m">${esc(o.desc || '')}</p>${o.dead ? `<p><b>${fmt(o.dead)}</b> deaths recorded</p>` : ''}<p><a href="#camp/${esc(o.q)}">Open this camp's page</a></p>`;
  if (o.b) { const b = o.b; return `${x}<h3>${esc(b.n)}</h3><p>${badge(b.w)}<span class="note">${esc(dRange(b.t0, b.t1))}</span></p><p class="fs-m">${esc(b.res || '')}</p>${lossMini(b)}<p class="fs-m">${esc(b.sig || '')}</p><p><a class="btnlink" style="margin:0" href="#battle/${b.id}">Open the battle</a></p>`; }
  return `${x}<h3>${esc(o.n)}</h3><p class="note">${esc(KIND[o.k] || 'Event')} · ${esc(dRange(o.t0, o.t1))}${o.ap ? ' · position approximate' : ''}</p><p class="fs-m">${esc(o.desc || '')}</p>${o.dead ? `<p><b>${fmt(o.dead)}</b> dead</p>` : ''}<p><a href="#event/${esc(o.q)}">More about this event</a> ${o.wiki ? ' · ' + wlink(o.wiki) : ''}</p>`;
}
function lossMini(b) { const A = b.losA || {}, X = b.losX || {};
  const row = (n, L, s) => { const t = hi(L.t) ?? (((hi(L.k) || 0) + (hi(L.w) || 0) + (hi(L.m) || 0) + (hi(L.c) || 0)) || null); return `<dt>${n}</dt><dd>${t ? fmt(L.t ?? t) : '—'}${s ? ` <span class="note">of ${fmt(s)}</span>` : ''}</dd>`; };
  return `<dl>${row('Allied losses', A, b.strA)}${row('Axis losses', X, b.strX)}</dl>`; }

/* troop movements */
async function loadMoves() { if (D.MV) return D.MV; const j = await getJSON('data/moves.json').catch(() => ({forces: []}));
  D.MV = j.forces.map(f => { f.st = f.st.map(s => ({...s, t: d2t(s.d)})).filter(s => s.t != null); f.t0 = f.st[0]?.t; f.t1 = f.st.at(-1)?.t; f.th = f.st[0] ? theaterOf(f.st[0].la, f.st[0].lo) : '';
    f.ab = f.n.split(' / ')[0].split(' → ')[0].replace(/\s*\(.*?\)/g, '').replace(/Army Group/, 'AG').replace(/Panzer Army/, 'Pz Army').replace(/ Front$/, ' Fr.').replace(/Commander-in-Chief /, 'C-in-C ').replace(/Finnish Army of /, '').replace(/ Army$/, ' A.'); return f; }).filter(f => f.st.length > 1);
  D.MVI = Object.fromEntries(D.MV.map(f => [f.id, f])); return D.MV; }
function theaterOf(la, lo) { return lo > 95 || (lo < -100) ? (la > 18 && lo < 125 && lo > 95 ? 'C' : 'P') : lo > 60 ? 'C' : la < 37 && lo > -20 ? 'M' : lo > 21 && la > 44 ? 'E' : lo < -20 ? 'A' : 'W'; }
function mvAt(f, t) { if (f.t0 == null || t < f.t0 || t > f.t1) return null; const st = f.st; let i = d3.bisector(s => s.t).right(st, t) - 1; if (i < 0) i = 0; const a = st[i], b = st[i + 1];
  if (!b || b.t === a.t) return {la: a.la, lo: a.lo, t: a.t, note: a.note}; if (b.t - a.t > 150 && Math.hypot(b.la - a.la, (b.lo - a.lo) * Math.cos(a.la * Math.PI / 180)) * 111 > 600) return t - a.t < 30 ? {la: a.la, lo: a.lo, t: a.t, note: a.note} : b.t - t < 30 ? {la: b.la, lo: b.lo, t: b.t, note: b.note} : null; const k = (t - a.t) / (b.t - a.t); return {la: a.la + (b.la - a.la) * k, lo: a.lo + (b.lo - a.lo) * k, t: a.t, note: a.note}; }
