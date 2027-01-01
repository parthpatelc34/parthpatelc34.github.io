/* UI: lock screen, tree list, tree view, people table, person drawer, forms. */
(function () {
  'use strict';
  const $ = id => document.getElementById(id);
  const el = (tag, text, cls) => { const e = document.createElement(tag); if (text !== undefined) e.textContent = text; if (cls) e.className = cls; return e; };
  const button = (text, fn, cls = 'btn') => { const b = el('button', text, cls); b.type = 'button'; b.addEventListener('click', fn); return b; };

  let trees = [], meta = null, tree = null, ix = null;
  let view = 'lock', selected = null, history = [], rowLimit = 200, lifeLimit = 100, adding = null, busy = false;
  let shared = null; // a read-only copy from someone else: held in memory only

  /* Photos are decrypted as they are needed, then the screen is redrawn once. */
  const photoCache = new Map();
  let repaint;
  function photoUrl(id) {
    if (photoCache.has(id)) return photoCache.get(id);
    photoCache.set(id, null);
    if (!shared) Store.photo(id).then(url => {
      if (!url) return void photoCache.delete(id); // not fetched from GitHub yet
      photoCache.set(id, url);
      clearTimeout(repaint); repaint = setTimeout(render, 60);
    }).catch(e => console.warn(e));
    return null;
  }

  /* In-app replacement for prompt/confirm/alert. Resolves to null if cancelled,
     otherwise the typed text (with an input) or true. */
  function ask({ title, text = '', input, value = '', ok = 'OK', danger = false, cancel = true, optional = false }) {
    const d = $('ask'), i = $('ask-input');
    $('ask-title').textContent = title; $('ask-text').textContent = text;
    i.hidden = !input; i.type = input || 'text'; i.value = value; i.required = !!input && !optional;
    $('ask-ok').textContent = ok; $('ask-ok').className = 'btn ' + (danger ? 'destroy' : 'primary');
    $('ask-cancel').hidden = !cancel;
    d.returnValue = '';
    d.showModal();
    if (input) i.select(); else $('ask-ok').focus();
    return new Promise(res => d.addEventListener('close', () => res(d.returnValue !== 'ok' ? null : input ? i.value : true), { once: true }));
  }
  // Enter in the text box must confirm, not press the first (Cancel) button
  $('ask-input').addEventListener('keydown', e => { if (e.key === 'Enter') { e.preventDefault(); $('askform').requestSubmit($('ask-ok')); } });

  function toast(msg, ms = 3000) {
    const t = $('toast'); t.textContent = msg; t.classList.add('on');
    clearTimeout(toast.h); if (ms) toast.h = setTimeout(() => t.classList.remove('on'), ms);
  }
  const saveFailed = e => { console.error(e); toast('Could not save. Download a backup now.', 0); };

  function save() {
    meta.count = Object.keys(tree.people).length;
    meta.changed = Date.now();
    Store.write(trees, meta.id, tree).catch(saveFailed);
  }

  /* Every edit goes through here so it can be undone. */
  function change(fn) {
    if (shared) return 'This copy is read-only.';
    const before = JSON.stringify(tree);
    const err = fn();
    if (err) { tree = JSON.parse(before); ix = FT.index(tree); return err; }
    history.push(before); if (history.length > 30) history.shift();
    ix = FT.index(tree);
    save(); render();
    return null;
  }

  function show(v) {
    view = v;
    for (const s of document.querySelectorAll('.view')) s.classList.toggle('on', s.id === 'v-' + v);
    document.body.classList.toggle('on-tree', v === 'tree');
    const inTree = v === 'tree' || v === 'people' || v === 'timeline';
    $('tabs').hidden = $('treesel').hidden = $('searchbox').hidden = $('undo').hidden = $('pdf').hidden = !inTree;
    $('lock').hidden = v === 'lock';
    $('syncbtn').hidden = v === 'lock';
    for (const b of $('tabs').children) b.classList.toggle('on', b.dataset.v === v);
    $('tabs').dataset.on = v;
    if (!inTree) closeDrawer();
    render();
  }

  function render() {
    if (view === 'home') renderHome();
    if (view === 'tree') renderTree();
    if (view === 'people') renderPeople();
    if (view === 'timeline') renderTimeline();
    $('undo').disabled = !history.length;
    if (selected && tree && view !== 'home' && view !== 'lock') renderDrawer();
  }

  /* ---------- lock ---------- */
  async function showLock() {
    const exists = await Store.exists();
    $('lock-title').textContent = exists ? 'Unlock' : 'Choose a passphrase';
    $('lock-note').textContent = exists ? '' :
      'It encrypts your family data. There is no reset: if you forget it, the data cannot be recovered. Use at least 12 characters, such as four unrelated words.';
    $('pass2row').hidden = exists;
    $('pass').value = $('pass2').value = ''; $('lock-error').textContent = '';
    show('lock');
    $('pass').focus();
  }
  $('lockform').addEventListener('submit', async e => {
    e.preventDefault();
    if (busy) return;
    const pass = $('pass').value, err = $('lock-error');
    const exists = await Store.exists();
    if (!exists && pass.length < 12) return void (err.textContent = 'Use at least 12 characters.');
    if (!exists && pass !== $('pass2').value) return void (err.textContent = 'The two passphrases do not match.');
    busy = true; err.textContent = '';
    try {
      if (exists) await Store.unlock(pass); else await Store.create(pass);
      trees = await Store.trees();
      $('pass').value = $('pass2').value = '';
      show('home');
      Sync.start();
    } catch (x) {
      console.error(x);
      err.textContent = exists ? 'That passphrase did not work.' : 'Could not set up storage in this browser.';
    }
    busy = false;
  });
  // reloading drops the key and every decrypted name from the page and from memory
  async function lock() {
    if (!shared && !await Sync.flush() && !await ask({ title: 'Not saved to GitHub', text: 'The latest changes are kept in this browser and will be sent next time. Lock anyway?', ok: 'Lock' })) return;
    location.reload();
  }
  $('lock').addEventListener('click', lock);

  /* ---------- home ---------- */
  function renderHome() {
    const cards = $('cards'); cards.textContent = '';
    $('v-home').querySelector('h1').textContent = shared ? 'Shared with you' : 'Your trees';
    if (!trees.length) cards.append(el('p', 'No trees yet. Create one to start adding people, or import a GEDCOM file.', 'note'));
    for (const m of trees) {
      const c = el('article', undefined, 'card');
      c.append(el('h2', m.name), el('p', `${(m.count || 0).toLocaleString()} ${m.count === 1 ? 'person' : 'people'}`, 'note'));
      const bar = el('div', undefined, 'bar end');
      if (!shared) bar.append(button('Delete', () => deleteTree(m), 'btn danger'), button('Rename', () => renameTree(m)), button('GEDCOM', () => exportGedcom(m)));
      bar.append(button('Open', () => openTree(m.id), 'btn primary'));
      c.append(bar); cards.append(c);
    }
    const changed = Math.max(0, ...trees.map(t => t.changed || 0));
    const backed = +localStorage.getItem('ft-backup') || 0;
    $('backup-note').textContent = shared ? 'A read-only copy. Nothing is stored in this browser; close it with the lock button.' : Sync.state !== 'off' ? 'Your trees are also saved, encrypted, to your private GitHub repository.' : !changed ? '' : changed > backed ?
      'You have changes that are not in a backup file. This data lives only in this browser until you download one.' :
      'Your latest backup includes every change.';
  }
  async function newTree() {
    const name = (await ask({ title: 'New tree', text: 'Give it a name.', input: 'text', ok: 'Create' }) || '').trim();
    if (!name) return;
    const m = { id: FT.uid('t'), name, count: 0, changed: Date.now() };
    trees.push(m);
    await Store.write(trees, m.id, FT.empty()).catch(saveFailed);
    openTree(m.id);
  }
  async function renameTree(m) {
    const name = (await ask({ title: 'Rename tree', input: 'text', value: m.name, ok: 'Rename' }) || '').trim();
    if (!name) return;
    m.name = name; m.changed = Date.now();
    Store.write(trees).catch(saveFailed); render();
  }
  async function deleteTree(m) {
    const typed = await ask({ title: `Delete “${m.name}”?`, text: `This permanently deletes the tree and its ${m.count || 0} people. Type the tree’s name to confirm.`, input: 'text', ok: 'Delete', danger: true });
    if (typed !== m.name) return;
    trees = trees.filter(x => x !== m);
    Store.remove(trees, m.id).catch(saveFailed); render();
  }
  async function openTree(id) {
    tree = shared ? shared.data[id] : await Store.load(id); meta = trees.find(x => x.id === id);
    ix = FT.index(tree); history = []; selected = null; rowLimit = 200; lifeLimit = 100; $('filter').value = $('year').value = '';
    closeDrawer();
    const sel = $('treesel'); sel.textContent = '';
    for (const m of trees) sel.append(new Option(m.name, m.id, false, m.id === id));
    show('tree'); TreeView.center($('canvas'), false, true);
  }
  $('newtree').addEventListener('click', newTree);
  $('home').addEventListener('click', () => { if (view !== 'lock') show('home'); });
  $('treesel').addEventListener('change', e => openTree(e.target.value));

  /* ---------- files ---------- */
  function download(text, name, type = 'application/json') {
    const a = el('a');
    a.href = URL.createObjectURL(new Blob([text], { type }));
    a.download = name;
    a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 1000);
  }
  const today = () => new Date().toISOString().slice(0, 10);
  $('backup').addEventListener('click', async () => {
    download(await Store.backup(), `familytree-backup-${today()}.json`);
    localStorage.setItem('ft-backup', Date.now()); renderHome();
  });

  async function exportGedcom(m) {
    if (!await ask({ title: 'Export as GEDCOM?', text: 'GEDCOM files are not encrypted: anyone with the file can read every name and date. Photos are not included.', ok: 'Export' })) return;
    download(Gedcom.write(await Store.load(m.id)), `${m.name.replace(/[^\p{L}\p{N} _-]+/gu, '').trim() || 'family'}.ged`, 'text/plain');
  }
  $('gedcom').addEventListener('change', async e => {
    const file = e.target.files[0]; e.target.value = '';
    if (!file) return;
    let result, warning;
    try {
      const d = Gedcom.decode(await file.arrayBuffer()); warning = d.warning;
      result = Gedcom.read(d.text);
    } catch (x) { console.error(x); return void ask({ title: 'Could not import', text: 'That does not look like a GEDCOM file with people in it.', cancel: false }); }
    const count = Object.keys(result.tree.people).length;
    const name = (await ask({ title: `Import ${count.toLocaleString()} ${count === 1 ? 'person' : 'people'}`, text: ['They go into a new tree. Give it a name.', warning, ...result.notes].filter(Boolean).join(' '), input: 'text', value: file.name.replace(/\.(ged|gedcom)$/i, ''), ok: 'Import' }) || '').trim();
    if (!name) return;
    const m = { id: FT.uid('t'), name, count, changed: Date.now() };
    trees.push(m);
    await Store.write(trees, m.id, result.tree).catch(saveFailed);
    openTree(m.id);
  });

  /* Names only for the living, so a copy that travels gives little away about them. */
  function forSharing(t, hide, used) {
    t = JSON.parse(JSON.stringify(t));
    const alive = new Set(Object.values(t.people).filter(p => Family.living(p)).map(p => p.id));
    for (const u of Object.values(t.unions)) u.children = FT.children(t, u); // keep birth order without the dates
    if (hide) {
      for (const id of alive) {
        const p = t.people[id];
        for (const f of FT.FIELDS) if (!['given', 'surname', 'sex'].includes(f)) delete p[f];
      }
      for (const u of Object.values(t.unions)) if (u.partners.some(id => alive.has(id))) delete u.date;
    }
    for (const p of Object.values(t.people)) if (p.photo) used.add(p.photo);
    return t;
  }
  $('share-open').addEventListener('click', () => {
    if (!trees.length) return toast('Create a tree first.');
    $('shareform').reset(); $('share-error').textContent = '';
    const box = $('share-trees'); box.textContent = '';
    for (const m of trees) {
      const l = el('label', undefined, 'check'), c = el('input');
      c.type = 'checkbox'; c.value = m.id; c.checked = trees.length === 1;
      l.append(c, m.name); box.append(l);
    }
    $('sharedlg').showModal();
  });
  $('share-close').addEventListener('click', () => $('sharedlg').close());
  $('shareform').addEventListener('submit', async e => {
    e.preventDefault();
    const err = $('share-error'), pass = $('share-pass').value;
    const ids = [...$('share-trees').querySelectorAll('input:checked')].map(c => c.value);
    if (!ids.length) return void (err.textContent = 'Pick at least one tree.');
    if (pass.length < 12) return void (err.textContent = 'Use at least 12 characters, such as four unrelated words.');
    if (pass !== $('share-pass2').value) return void (err.textContent = 'The two passphrases do not match.');
    $('share-go').disabled = true; err.textContent = '';
    try {
      const used = new Set(), data = {}, photos = {};
      for (const id of ids) data[id] = forSharing(await Store.load(id), $('share-hide').checked, used);
      for (const id of used) { const url = await Store.photo(id); if (url) photos[id] = url; }
      download(await Store.sealShare(pass, { trees: trees.filter(m => ids.includes(m.id)), data, photos }), `family-share-${today()}.json`);
      $('sharedlg').close(); toast('Saved the file. Send the passphrase separately.', 6000);
    } catch (x) { console.error(x); err.textContent = 'Could not make the file.'; }
    $('share-go').disabled = false;
  });
  $('open-share').addEventListener('change', async e => {
    const file = e.target.files[0]; e.target.value = '';
    if (!file) return;
    const pass = await ask({ title: 'Passphrase for this copy', text: 'The person who sent the file has it.', input: 'password', ok: 'Open' });
    if (!pass) return;
    try { shared = await Store.openShare(pass, await file.text()); }
    catch (x) { console.error(x); return void ask({ title: 'Could not open it', text: 'Wrong passphrase, or not a shared family tree file.', cancel: false }); }
    trees = shared.trees; photoCache.clear();
    for (const [id, url] of Object.entries(shared.photos)) if (/^data:image\//.test(url)) photoCache.set(id, url);
    document.body.classList.add('readonly');
    show('home');
  });

  async function restore(e) {
    const file = e.target.files[0]; e.target.value = '';
    if (!file) return;
    if (await Store.exists() && !await ask({ title: 'Replace everything?', text: 'Restoring replaces every tree stored in this browser with the ones in the file.', ok: 'Continue', danger: true })) return;
    const pass = await ask({ title: 'Backup passphrase', text: 'Enter the passphrase for this backup file.', input: 'password', ok: 'Restore' });
    if (!pass) return;
    const cfg = await Store.getSync().catch(() => null);
    try { await Store.restore(await file.text(), pass); }
    catch (x) { console.error(x); return void ask({ title: 'Could not restore', text: 'Wrong passphrase, or not a backup file. Nothing was changed.', cancel: false }); }
    if (cfg) await Store.setSync({ ...cfg, syncedRev: -1 }); // the restored trees still need saving
    trees = await Store.trees(); tree = null; show('home'); toast('Backup restored.');
    Sync.start();
  }
  $('restore').addEventListener('change', restore);
  $('restore-lock').addEventListener('change', restore);

  /* ---------- saving to GitHub ---------- */
  const STATUS = { off: 'Set up saving', pending: 'Not saved yet', saving: 'Saving…', saved: 'Saved', behind: 'Update waiting',
    offline: 'Offline', busy: 'GitHub busy', token: 'Check token', repo: 'Check repository', public: 'Repository is public',
    conflict: 'Choose a version', passphrase: 'Passphrase differs', changed: 'Not saved yet', error: 'Not saved' };
  const EXPLAIN = {
    token: 'GitHub refused the token. It may have expired or lack write access. Paste a new one.',
    repo: 'That repository was not found. Check the name, and that the token includes it.',
    public: 'That repository is public. Family data is only saved to a private one.',
    offline: 'GitHub cannot be reached. Changes are kept here and sent when you are back online.',
    conflict: 'Both this device and GitHub have changed since they last matched. Choose which to keep. The other GitHub version stays in the repository’s history; this device’s changes would be replaced, so download a backup first if unsure.',
    passphrase: 'The trees on GitHub use a different passphrase. Keep this device’s version, or disconnect.',
    nothing: 'Nothing has been saved to that repository yet. Connect from the device that has your trees first.',
    busy: 'GitHub is limiting requests. It will try again shortly.',
    error: 'Saving failed. Your changes are still in this browser.'
  };
  const dlg = $('syncdlg');
  let loadMode = false;

  async function paintSync() {
    const cfg = loadMode ? null : await Store.getSync(), s = Sync.state;
    const fix = ['token', 'repo', 'public'].includes(s), choose = s === 'conflict' || s === 'passphrase';
    $('sync-title').textContent = loadMode ? 'Load from GitHub' : 'Save to GitHub';
    $('sync-text').textContent = loadMode ? 'Fetches your saved trees into this browser.' : !cfg ? 'Your trees are encrypted before they leave this browser.' :
      EXPLAIN[s] || `${STATUS[s]} · ${cfg.repo}`;
    $('sync-fields').hidden = !!cfg && !fix;
    $('sync-passrow').hidden = !loadMode;
    $('sync-off').hidden = !cfg;
    $('sync-theirs').hidden = !(cfg && s === 'conflict');
    $('sync-mine').hidden = !(cfg && choose);
    $('sync-go').hidden = choose;
    $('sync-go').textContent = loadMode ? 'Load' : !cfg ? 'Connect' : fix ? 'Update' : 'Save now';
  }
  function openSync(load) {
    loadMode = load;
    $('syncform').reset(); $('sync-error').textContent = '';
    $('sync-repo').value = 'parthpatelc34/familytree-data';
    paintSync().then(async () => {
      const cfg = !load && await Store.getSync();
      if (cfg) $('sync-repo').value = cfg.repo;
      if (!dlg.open) dlg.showModal();
      ($('sync-fields').hidden ? $('sync-close') : $('sync-token')).focus(); // not Disconnect
    });
  }
  $('syncbtn').addEventListener('click', () => openSync(false));
  $('fromgithub').addEventListener('click', () => openSync(true));
  $('sync-close').addEventListener('click', () => dlg.close());
  $('sync-mine').addEventListener('click', () => Sync.run('local'));
  $('sync-theirs').addEventListener('click', () => Sync.run('remote'));
  $('sync-off').addEventListener('click', async () => { await Sync.disconnect(); dlg.close(); render(); toast('Disconnected. Your trees stay in this browser.'); });
  $('syncform').addEventListener('submit', async e => {
    e.preventDefault();
    const err = $('sync-error'), repo = $('sync-repo').value.trim(), token = $('sync-token').value.trim();
    err.textContent = '';
    if (!$('sync-fields').hidden && (!repo || !token || (loadMode && !$('sync-pass').value))) return void (err.textContent = 'Fill in every box.');
    const go = $('sync-go'); go.disabled = true;
    try {
      if (loadMode) {
        if (await Store.exists() && !await ask({ title: 'Replace what is here?', text: 'Loading replaces every tree stored in this browser with the ones on GitHub.', ok: 'Replace', danger: true })) return;
        await Sync.load(repo, token, $('sync-pass').value);
        trees = await Store.trees(); dlg.close(); show('home'); Sync.start();
      } else {
        if ($('sync-fields').hidden) await Sync.run(); else await Sync.connect(repo, token);
        $('sync-token').value = '';
        render();
      }
    } catch (x) {
      err.textContent = EXPLAIN[x.code] || (x.name === 'OperationError' ? 'That passphrase did not work.' : EXPLAIN.error);
    } finally { go.disabled = false; }
  });

  Sync.init({
    status(s) {
      $('syncbtn').dataset.state = s;
      $('syncbtn').querySelector('span').textContent = STATUS[s] || STATUS.error;
      if (dlg.open) paintSync();
      else if (s === 'conflict' && view !== 'lock') openSync(false);
    },
    photos() { photoCache.clear(); render(); },
    // never swap the data underneath an open form
    canPull: () => !$('dlg').open && !$('ask').open,
    async pulled() {
      trees = await Store.trees();
      photoCache.clear();
      const open = meta && ['tree', 'people', 'timeline'].includes(view) && trees.find(t => t.id === meta.id);
      if (open) { const v = view, focus = tree.focus; await openTree(open.id); if (tree.people[focus]) tree.focus = focus; show(v); }
      else { tree = meta = null; show('home'); }
      toast('Updated with changes from GitHub.');
    }
  });

  /* ---------- tree ---------- */
  let across = false; // left to right instead of top to bottom
  try { across = localStorage.getItem('ft-layout') === 'across'; } catch (e) {}
  function paintOrient() {
    const b = $('orient'), label = across ? 'Top to bottom' : 'Left to right';
    b.setAttribute('aria-pressed', across); b.title = 'Switch to ' + label.toLowerCase();
  }
  paintOrient();
  $('orient').addEventListener('click', () => {
    across = !across;
    try { localStorage.setItem('ft-layout', across ? 'across' : 'down'); } catch (e) {}
    paintOrient(); renderTree(); TreeView.center($('canvas'));
  });
  function renderTree() {
    const canvas = $('canvas');
    if (!Object.keys(tree.people).length) {
      const box = el('div', undefined, 'empty');
      box.append(el('p', 'This tree is empty. Start with yourself or anyone you know well.', 'note'),
        button('Add the first person', () => openForm('solo'), 'btn primary edit'));
      canvas.textContent = ''; canvas.append(box); return;
    }
    if (!tree.people[tree.focus]) tree.focus = Object.keys(tree.people)[0];
    TreeView.draw(canvas, tree, tree.focus, selected, +$('up').value, +$('down').value, across, pick, photoUrl);
  }
  /* Select a person and recentre the tree on them. */
  function pick(id) {
    selected = id; tree.focus = id;
    openDrawer();
    if (view === 'tree') { renderTree(); TreeView.center($('canvas')); }
  }
  function goTo(id) { selected = id; tree.focus = id; show('tree'); openDrawer(); TreeView.center($('canvas')); }
  for (const id of ['up', 'down']) $(id).addEventListener('change', () => { renderTree(); TreeView.center($('canvas')); });
  $('fit').addEventListener('click', () => TreeView.center($('canvas'), true));
  $('zoomin').addEventListener('click', () => TreeView.zoomBy(1.3));
  $('zoomout').addEventListener('click', () => TreeView.zoomBy(1 / 1.3));
  $('addfirst').addEventListener('click', () => openForm('solo'));
  for (const b of $('tabs').children) b.addEventListener('click', () => { if (b.dataset.v === 'timeline') closeDrawer(); show(b.dataset.v); if (view === 'tree') TreeView.center($('canvas')); });

  /* ---------- timeline ---------- */
  function renderTimeline() {
    Timeline.coming($('coming'), tree, goTo);
    renderLives();
  }
  function renderLives() {
    const at = +$('year').value;
    $('morelives').hidden = !Timeline.years($('lives'), tree, { at: at >= 1000 ? at : 0, limit: lifeLimit, open: goTo });
  }
  $('year').addEventListener('input', () => { lifeLimit = 100; renderLives(); });
  $('morelives').addEventListener('click', () => { lifeLimit += 400; renderLives(); });

  /* ---------- people ---------- */
  function renderPeople() {
    const q = $('filter').value.trim().toLowerCase();
    const list = FT.sorted(tree).filter(p => !q || [p.given, p.surname, p.maiden, p.birthPlace, p.deathPlace].join(' ').toLowerCase().includes(q));
    const body = $('rows'); body.textContent = '';
    for (const p of list.slice(0, rowLimit)) {
      const tr = el('tr'); tr.tabIndex = 0;
      for (const v of [p.surname, p.given, p.birth, p.birthPlace, p.death || (p.deceased ? 'yes' : '')]) tr.append(el('td', v || ''));
      const open = () => goTo(p.id);
      tr.addEventListener('click', open);
      tr.addEventListener('keydown', e => { if (e.key === 'Enter') open(); });
      body.append(tr);
    }
    $('count').textContent = `${list.length.toLocaleString()} ${list.length === 1 ? 'person' : 'people'}`;
    $('morerows').hidden = list.length <= rowLimit;
  }
  $('filter').addEventListener('input', () => { rowLimit = 200; renderPeople(); });
  $('morerows').addEventListener('click', () => { rowLimit += 500; renderPeople(); });

  /* ---------- search ---------- */
  $('search').addEventListener('input', () => {
    const words = $('search').value.trim().toLowerCase().split(/\s+/).filter(Boolean), list = $('results');
    list.textContent = '';
    if (!words.length) return void (list.hidden = true);
    const hits = [];
    for (const p of Object.values(tree.people)) {
      const hay = [p.given, p.surname, p.maiden, p.birth].join(' ').toLowerCase();
      if (words.every(w => hay.includes(w))) { hits.push(p); if (hits.length === 30) break; }
    }
    for (const p of hits) {
      const li = el('li'), par = ix.parentOf.get(p.id);
      const extra = [FT.lifespan(p), par && par.partners.length ? 'child of ' + FT.name(tree.people[par.partners[0]]) : ''].filter(Boolean).join(' · ');
      li.append(button(FT.name(p) + (extra ? ' — ' + extra : ''), () => { list.hidden = true; $('search').value = ''; goTo(p.id); }, ''));
      list.append(li);
    }
    if (!hits.length) list.append(el('li', 'No match', 'note'));
    list.hidden = false;
  });
  $('search').addEventListener('keydown', e => { if (e.key === 'Enter') { const b = $('results').querySelector('button'); if (b) b.click(); } });
  document.addEventListener('click', e => { if (!$('searchbox').contains(e.target)) $('results').hidden = true; });

  /* ---------- drawer ---------- */
  function openDrawer() { renderDrawer(); $('drawer').classList.add('on'); }
  function closeDrawer() { $('drawer').classList.remove('on'); selected = null; }
  function renderDrawer() {
    const d = $('drawer'), p = tree.people[selected];
    d.textContent = '';
    if (!p) return closeDrawer();
    const close = button('✕', () => { closeDrawer(); if (view === 'tree') { renderTree(); TreeView.center($('canvas')); } }, 'btn icon x');
    close.setAttribute('aria-label', 'Close');
    const url = p.photo && photoUrl(p.photo);
    const face = url ? el('img', undefined, 'face') : el('div', [p.given, p.surname].filter(Boolean).map(s => Array.from(s)[0]).join('').toUpperCase(), 'face sex-' + (p.sex || 'u'));
    if (url) { face.src = url; face.alt = ''; } else face.setAttribute('aria-hidden', 'true');
    d.append(close, face, el('h2', FT.name(p)), el('p', FT.lifespan(p), 'note'));
    const dl = el('dl');
    const add = (k, v) => { if (v) dl.append(el('dt', k), el('dd', v)); };
    add('Born as', p.maiden);
    add('Born', [p.birth, p.birthPlace].filter(Boolean).join(', '));
    add('Died', [p.death, p.deathPlace].filter(Boolean).join(', ') || (p.deceased ? 'Yes' : ''));
    add('Notes', p.notes);
    add('Sources', p.sources);
    d.append(dl);
    if (!shared) for (const w of FT.warnings(tree, p.id, ix)) d.append(el('div', w, 'warn'));
    const bar = el('div', undefined, 'bar');
    bar.append(button('Add parents', () => openForm('parents', p.id), 'btn primary edit'),
      button('Add partner', () => openForm('partner', p.id), 'btn primary edit'),
      button('Add child', () => openForm('child', p.id), 'btn primary edit'),
      button('Add sibling', () => openForm('sibling', p.id), 'btn primary edit'),
      button('How are we related?', () => openRelate(p.id)),
      button('Edit', () => openForm('edit', p.id), 'btn edit'),
      button('Delete', async () => {
        if (!await ask({ title: `Delete ${FT.name(p)}?`, text: 'You can undo this until you close the tree.', ok: 'Delete', danger: true })) return;
        change(() => { FT.removePerson(tree, p.id); closeDrawer(); });
      }, 'btn danger edit'));
    d.append(bar);

    d.append(el('h3', 'Family'));
    const visit = id => view === 'tree' ? pick(id) : goTo(id);
    const rel = (label, id, union, cut, extra) => {
      const r = el('div', undefined, 'rel'), who = el('div', undefined, 'who');
      who.append(button(FT.name(tree.people[id]), () => visit(id), 'name'));
      if (extra) who.append(extra);
      r.append(el('span', label), who);
      if (union) r.append(button('Unlink', async () => { if (await ask({ title: 'Remove this link?', text: 'Both people stay in the tree.', ok: 'Unlink', danger: true })) change(() => FT.unlink(tree, union, cut)); }, 'cut edit'));
      d.append(r);
    };
    const parentSets = ix.parents(p.id);
    let any = false;
    for (const u of parentSets) {
      const kind = FT.KINDS[FT.kindOf(u, p.id)];
      for (const x of u.partners) { rel(kind ? kind + ' parent' : 'Parent', x, u.id, p.id); any = true; }
    }
    const sibs = [...new Set(parentSets.flatMap(u => FT.children(tree, u)))].filter(c => c !== p.id);
    for (const x of sibs) {
      const shares = ix.parents(x).some(u => u.partners.length === 2 && parentSets.includes(u));
      const half = !shares && ix.parents(x).some(u => u.partners.length === 2) && parentSets.some(u => u.partners.length === 2);
      rel(half ? 'Half sibling' : 'Sibling', x); any = true;
    }
    for (const u of ix.unions(p.id)) {
      for (const x of u.partners) if (x !== p.id) {
        const married = el('span', u.date ? 'Married ' + u.date : '', 'married');
        const set = button(u.date ? 'Change' : 'Add marriage date', () => marriageDate(u.id), 'linkbtn edit');
        const line = el('div'); line.append(married, ' ', set);
        rel('Partner', x, u.id, x, line); any = true;
      }
      for (const x of FT.children(tree, u)) {
        const kind = FT.KINDS[FT.kindOf(u, x)];
        rel(kind ? kind + ' child' : 'Child', x, u.id, x); any = true;
      }
    }
    if (!any) d.append(el('p', 'No relatives linked yet.', 'note'));

    // birth order, among the children of this person's own parents
    const own = ix.parentOf.get(p.id);
    if (!shared && own && own.children.length > 1) {
      d.append(el('h3', 'Birth order'), el('p', 'Oldest first. Birth dates order themselves; use the arrows for the rest.', 'note'));
      const list = el('ol', undefined, 'order');
      for (const id of FT.children(tree, own)) {
        const li = el('li', undefined, id === p.id ? 'me' : '');
        li.append(el('span', FT.name(tree.people[id]) + (tree.people[id].birth ? ' · ' + tree.people[id].birth : '')));
        for (const [by, arrow, word] of [[-1, '↑', 'earlier'], [1, '↓', 'later']]) {
          const b = button(arrow, () => { change(() => FT.move(tree, tree.unions[own.id], id, by)); if (view === 'tree') TreeView.center($('canvas')); }, 'btn icon');
          b.disabled = !FT.canMove(tree, own, id, by);
          b.setAttribute('aria-label', `Move ${FT.name(tree.people[id])} ${word}`);
          li.append(b);
        }
        list.append(li);
      }
      d.append(list);
    }
  }
  async function marriageDate(unionId) {
    const date = await ask({ title: 'Marriage date', text: 'For example 2 Jun 1988. Clear the box to remove it.', input: 'text', value: tree.unions[unionId].date || '', ok: 'Save', optional: true });
    if (date === null) return;
    change(() => { const u = tree.unions[unionId]; if (date.trim()) u.date = date.trim(); else delete u.date; });
  }

  /* ---------- how are two people related? ---------- */
  let relMap = new Map();
  function labels(skip) {
    const map = new Map();
    for (const x of FT.sorted(tree)) {
      if (x.id === skip) continue;
      let label = FT.name(x) + (x.birth ? ' · ' + x.birth : ''), n = 2;
      while (map.has(label)) label = `${FT.name(x)}${x.birth ? ' · ' + x.birth : ''} #${n++}`;
      map.set(label, x.id);
    }
    return map;
  }
  function openRelate(id) {
    if (Object.keys(tree.people).length < 2) return toast('Add at least two people first.');
    relMap = labels();
    const list = $('rellist'); list.textContent = '';
    for (const l of relMap.keys()) list.append(new Option(l));
    $('rel-a').value = [...relMap].find(([, v]) => v === id)?.[0] || '';
    $('rel-b').value = '';
    showRelation();
    $('reldlg').showModal();
    $(id ? 'rel-b' : 'rel-a').focus();
  }
  function showRelation() {
    const a = relMap.get($('rel-a').value), b = relMap.get($('rel-b').value), out = $('rel-text'), path = $('rel-path');
    out.textContent = ''; path.textContent = '';
    if (!a || !b) return void (out.textContent = 'Pick two names.');
    const r = Family.relate(tree, a, b);
    if (!r) return void (out.textContent = 'No link is recorded between them.');
    const nm = id => FT.name(tree.people[id]);
    out.textContent = a === b ? 'That is the same person.' : `${nm(b)} is ${nm(a)}’s ${r.text}.`;
    if (a === b) return;
    const box = (id, how) => {
      const wrap = el('div', undefined, 'step');
      if (how) wrap.append(el('small', how));
      wrap.append(button(nm(id), () => { $('reldlg').close(); goTo(id); }, 'btn' + (id === a || id === b ? ' primary' : '')));
      return wrap;
    };
    const blood = r.blood;
    if (blood && blood.up && blood.down) { // two lines coming down from the shared ancestor
      const top = el('div', undefined, 'apex');
      top.append(el('small', blood.top.length > 1 ? 'Shared ancestors' : 'Shared ancestor'), ...blood.top.map(id => box(id)));
      const sides = el('div', undefined, 'sides');
      for (const line of [blood.left, blood.right]) {
        const col = el('div');
        for (const id of line.slice(0, -1).reverse()) col.append(box(id, '↓ child'));
        sides.append(col);
      }
      path.append(top, sides);
    } else {
      path.append(box(a));
      for (const step of r.steps) path.append(box(step.id, ({ parent: '↑ parent', child: '↓ child', partner: '— partner' })[step.how]));
    }
  }
  for (const id of ['rel-a', 'rel-b']) $(id).addEventListener('input', showRelation);
  $('relate').addEventListener('click', () => openRelate(selected));

  /* ---------- add / edit form ---------- */
  const form = $('personform');
  const TITLES = { solo: 'Add person', parents: 'Add parents of ', partner: 'Add a partner of ', child: 'Add a child of ', sibling: 'Add a sibling of ', edit: 'Edit ' };
  let existingMap = new Map(), saving = false;
  const slots = [Forms.slot(true), Forms.slot(false)];
  $('slots').append(...slots.map(s => s.el));

  /* A partner's sex starts as the other one; the dropdown is there to change it. */
  const opposite = sex => sex === 'm' ? 'f' : sex === 'f' ? 'm' : '';
  let secondChosen = false;
  slots[0].inputs.sex.addEventListener('change', () => {
    if (adding.mode === 'parents' && !secondChosen) slots[1].inputs.sex.value = opposite(slots[0].inputs.sex.value);
  });
  slots[1].inputs.sex.addEventListener('change', () => { secondChosen = true; });

  function openForm(mode, id) {
    if (shared) return;
    adding = { mode, id };
    form.reset();
    const p = tree.people[id], two = mode === 'parents';
    $('dlg-title').textContent = TITLES[mode] + (p ? FT.name(p) : '');
    $('dlg-error').textContent = '';
    const url = p && p.photo && photoUrl(p.photo);
    slots[0].reset(mode === 'edit' ? p : null, mode === 'edit' ? url : null);
    slots[1].reset();
    for (const s of slots) s.existingRow.hidden = mode === 'edit' || mode === 'solo';
    $('kind-row').hidden = !(two || mode === 'child');
    $('kind').value = two && ix.birth(id) && ix.birth(id).partners.length >= 2 ? 'adoptive' : 'birth';
    $('again').hidden = !(mode === 'child' || mode === 'sibling');
    $('union-row').hidden = $('share-row').hidden = true;
    if (mode === 'child' || mode === 'sibling') {
      const from = mode === 'child' ? p : (ix.parentOf.get(id) || { partners: [] }).partners.map(x => tree.people[x]).find(x => x.sex === 'm') || p;
      slots[0].prefill(from.sex === 'f' && mode === 'child' ? '' : from.surname);
    }
    if (two) slots[0].prefill(p.surname);
    if (mode === 'partner') slots[0].inputs.sex.value = opposite(p.sex);
    secondChosen = false;
    if (two) slots[1].inputs.sex.value = 'f';
    layoutParents();
    if (mode === 'child') {
      const sel = $('union'); sel.textContent = '';
      for (const u of ix.unions(id)) { const o = u.partners.find(x => x !== id); if (o) sel.append(new Option(FT.name(tree.people[o]), u.id)); }
      sel.append(new Option('Not recorded', ''));
      $('union-row').hidden = sel.options.length < 2;
    }
    if (mode === 'partner') {
      const solo = ix.unions(id).find(u => u.partners.length === 1 && u.children.length);
      if (solo) {
        $('share-row').hidden = false; $('share').checked = true; $('share').dataset.union = solo.id;
        $('share-row').querySelector('span').textContent = 'Also a parent of ' + solo.children.map(c => FT.name(tree.people[c])).join(', ');
      }
    }
    if (mode !== 'edit' && mode !== 'solo') {
      const list = $('namelist'); list.textContent = ''; existingMap = labels(id);
      for (const l of existingMap.keys()) list.append(new Option(l));
    }
    if (!$('dlg').open) $('dlg').showModal();
    $('dlg').scrollTop = 0;
    slots[0].inputs.given.focus();
  }

  /* Both parents side by side, unless one birth parent is already known. */
  function layoutParents() {
    const { mode, id } = adding, two = mode === 'parents';
    const known = two && $('kind').value === 'birth' ? (ix.birth(id) || { partners: [] }).partners : [];
    const both = two && known.length === 0;
    slots[1].el.hidden = !both;
    slots[0].title.hidden = !two;
    slots[0].title.textContent = known.length ? 'The other parent' : 'Parent 1';
    slots[1].title.textContent = 'Parent 2';
    $('dlg').classList.toggle('wide', both);
    $('dlg-note').textContent = !two ? '' : known.length >= 2 ? 'Both birth parents are already recorded. Choose another relationship above.' :
      known.length ? `${FT.name(tree.people[known[0]])} is already recorded.` : 'Fill in one or both. A parent left empty is skipped.';
    $('save').disabled = known.length >= 2;
    if (two) slots[0].inputs.sex.value = known.length === 1 ? opposite(tree.people[known[0]].sex) : 'm';
  }
  $('kind').addEventListener('change', () => { if (adding.mode === 'parents') layoutParents(); });
  $('cancel').addEventListener('click', () => $('dlg').close());

  async function submitForm(again) {
    if (saving) return;
    const { mode, id } = adding, err = $('dlg-error');
    const used = mode === 'parents' ? slots.filter(s => !s.el.hidden && !s.empty()) : [slots[0]];
    if (!used.length) return void (err.textContent = 'Fill in at least one parent.');
    const entries = used.map(s => s.read());
    for (const e of entries) {
      if (e.typed && !existingMap.has(e.typed)) return void (err.textContent = 'Pick a name from the list, or clear that box to add someone new.');
      if (!e.typed && !e.data.given && !e.data.surname) return void (err.textContent = 'Enter at least a given name or surname.');
    }
    const union = $('union').value || null, kind = $('kind').value;
    saving = true;
    let newIds = [], problem;
    try {
      for (const e of entries) if (!e.typed && e.file) {
        e.data.photo = FT.uid('f');
        const url = await Forms.shrink(e.file);
        await Store.putPhoto(e.data.photo, url);
        photoCache.set(e.data.photo, url);
      }
      problem = change(() => {
        if (mode === 'edit') return void FT.updatePerson(tree, id, entries[0].data);
        newIds = entries.map(e => e.typed ? existingMap.get(e.typed) : FT.addPerson(tree, e.data).id);
        const [newId] = newIds;
        if (mode === 'parents') return FT.addParents(tree, id, newIds, kind);
        if (mode === 'partner') return FT.addPartner(tree, id, newId, !$('share-row').hidden && $('share').checked ? $('share').dataset.union : null);
        if (mode === 'child') return FT.addChild(tree, id, newId, union, kind);
        if (mode === 'sibling') return FT.addSibling(tree, id, newId);
        tree.focus = newId;
      });
    } catch (x) { console.error(x); problem = 'Could not save that photo.'; }
    saving = false;
    if (problem) return void (err.textContent = problem);
    if (again) {
      openForm(mode, id);
      if (mode === 'child') { $('union').value = union || ''; $('kind').value = kind; }
      toast('Saved. Add the next one.');
      return;
    }
    $('dlg').close();
    if (mode === 'solo') pick(newIds[0]);
    for (const n of newIds) { const w = FT.warnings(tree, n, ix); if (w.length) { toast(w[0], 6000); break; } }
    if (view === 'tree') TreeView.center($('canvas'));
  }
  form.addEventListener('submit', e => { e.preventDefault(); submitForm(!!e.submitter && e.submitter.value === 'again'); });

  $('undo').addEventListener('click', () => {
    if (!history.length) return;
    tree = JSON.parse(history.pop()); ix = FT.index(tree);
    if (selected && !tree.people[selected]) closeDrawer();
    save(); render(); toast('Undone.');
  });

  /* ---------- PDF ---------- */
  $('pdf').addEventListener('click', async () => {
    if (!Object.keys(tree.people).length) return toast('Add someone first.');
    const b = $('pdf'); b.disabled = true;
    try {
      const photos = new Map();
      for (const p of Object.values(tree.people)) if (p.photo) {
        const url = shared ? photoCache.get(p.photo) : await Store.photo(p.photo);
        if (url) photos.set(p.photo, url);
      }
      await PDF.build(tree, meta.name, m => toast(m, 0), photos);
      toast('In the print window, choose “Save as PDF”.', 8000);
      $('toast').classList.remove('on');
      const title = document.title; document.title = meta.name + ' - family tree';
      window.print();
      document.title = title;
    } catch (x) { console.error(x); toast('Could not build the PDF.'); }
    b.disabled = false;
  });

  document.addEventListener('keydown', e => { if (e.key === 'Escape' && !$('dlg').open && $('drawer').classList.contains('on')) { closeDrawer(); render(); } });

  /* Ctrl+S / Cmd+S: save now instead of showing the browser's "Save page" box. */
  document.addEventListener('keydown', async e => {
    if (!(e.ctrlKey || e.metaKey) || e.altKey || e.key.toLowerCase() !== 's') return;
    e.preventDefault();
    if (view === 'lock' || shared || e.repeat || $('ask').open || $('syncdlg').open) return;
    if ($('dlg').open) { // keep what is typed in the form first
      await submitForm(false);
      if ($('dlg').open) return; // the form is showing what needs fixing
    }
    if (Sync.state === 'off') return openSync(false);
    await Store.flush();
    const s = await Sync.run();
    toast(s === 'saved' ? 'Saved to GitHub.' : STATUS[s] || STATUS.error);
  });

  // the top bar wraps on narrow windows; the tree and person panel start below it
  const bar = document.querySelector('.top');
  new ResizeObserver(() => document.documentElement.style.setProperty('--top', bar.offsetHeight + 'px')).observe(bar);

  if (!window.crypto || !crypto.subtle) {
    document.body.textContent = 'Open this page over https or from http://localhost — encryption is unavailable here.';
  } else showLock();
})();
