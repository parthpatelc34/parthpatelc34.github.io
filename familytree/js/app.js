/* UI: lock screen, tree list, tree view, people table, person drawer, forms. */
(function () {
  'use strict';
  const $ = id => document.getElementById(id);
  const el = (tag, text, cls) => { const e = document.createElement(tag); if (text !== undefined) e.textContent = text; if (cls) e.className = cls; return e; };
  const button = (text, fn, cls = 'btn') => { const b = el('button', text, cls); b.type = 'button'; b.addEventListener('click', fn); return b; };

  let trees = [], meta = null, tree = null, ix = null;
  let view = 'lock', selected = null, history = [], rowLimit = 200, adding = null, busy = false;

  /* In-app replacement for prompt/confirm/alert. Resolves to null if cancelled,
     otherwise the typed text (with an input) or true. */
  function ask({ title, text = '', input, value = '', ok = 'OK', danger = false, cancel = true }) {
    const d = $('ask'), i = $('ask-input');
    $('ask-title').textContent = title; $('ask-text').textContent = text;
    i.hidden = !input; i.type = input || 'text'; i.value = value; i.required = !!input;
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
    const inTree = v === 'tree' || v === 'people';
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
    $('undo').disabled = !history.length;
    if (selected && (view === 'tree' || view === 'people')) renderDrawer();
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
    if (!await Sync.flush() && !await ask({ title: 'Not saved to GitHub', text: 'The latest changes are kept in this browser and will be sent next time. Lock anyway?', ok: 'Lock' })) return;
    location.reload();
  }
  $('lock').addEventListener('click', lock);

  /* ---------- home ---------- */
  function renderHome() {
    const cards = $('cards'); cards.textContent = '';
    if (!trees.length) cards.append(el('p', 'No trees yet. Create one to start adding people.', 'note'));
    for (const m of trees) {
      const c = el('article', undefined, 'card');
      c.append(el('h2', m.name), el('p', `${(m.count || 0).toLocaleString()} ${m.count === 1 ? 'person' : 'people'}`, 'note'));
      const bar = el('div', undefined, 'bar end');
      bar.append(button('Delete', () => deleteTree(m), 'btn danger'), button('Rename', () => renameTree(m)), button('Open', () => openTree(m.id), 'btn primary'));
      c.append(bar); cards.append(c);
    }
    const changed = Math.max(0, ...trees.map(t => t.changed || 0));
    const backed = +localStorage.getItem('ft-backup') || 0;
    $('backup-note').textContent = Sync.state !== 'off' ? 'Your trees are also saved, encrypted, to your private GitHub repository.' : !changed ? '' : changed > backed ?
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
    tree = await Store.load(id); meta = trees.find(x => x.id === id);
    ix = FT.index(tree); history = []; selected = null; rowLimit = 200; $('filter').value = '';
    closeDrawer();
    const sel = $('treesel'); sel.textContent = '';
    for (const m of trees) sel.append(new Option(m.name, m.id, false, m.id === id));
    show('tree'); TreeView.center($('canvas'), false, true);
  }
  $('newtree').addEventListener('click', newTree);
  $('home').addEventListener('click', () => { if (view !== 'lock') show('home'); });
  $('treesel').addEventListener('change', e => openTree(e.target.value));

  /* ---------- backup ---------- */
  $('backup').addEventListener('click', async () => {
    const a = el('a');
    a.href = URL.createObjectURL(new Blob([await Store.backup()], { type: 'application/json' }));
    a.download = 'familytree-backup-' + new Date().toISOString().slice(0, 10) + '.json';
    a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 1000);
    localStorage.setItem('ft-backup', Date.now()); renderHome();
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
    // never swap the data underneath an open form
    canPull: () => !$('dlg').open && !$('ask').open,
    async pulled() {
      trees = await Store.trees();
      const open = meta && (view === 'tree' || view === 'people') && trees.find(t => t.id === meta.id);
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
        button('Add the first person', () => openForm('solo'), 'btn primary'));
      canvas.textContent = ''; canvas.append(box); return;
    }
    if (!tree.people[tree.focus]) tree.focus = Object.keys(tree.people)[0];
    TreeView.draw(canvas, tree, tree.focus, selected, +$('up').value, +$('down').value, across, pick);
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
  for (const b of $('tabs').children) b.addEventListener('click', () => { show(b.dataset.v); if (view === 'tree') TreeView.center($('canvas')); });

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
    const face = el('div', [p.given, p.surname].filter(Boolean).map(s => Array.from(s)[0]).join('').toUpperCase(), 'face sex-' + (p.sex || 'u'));
    face.setAttribute('aria-hidden', 'true');
    d.append(close, face, el('h2', FT.name(p)), el('p', FT.lifespan(p), 'note'));
    const dl = el('dl');
    const add = (k, v) => { if (v) dl.append(el('dt', k), el('dd', v)); };
    add('Born as', p.maiden);
    add('Born', [p.birth, p.birthPlace].filter(Boolean).join(', '));
    add('Died', [p.death, p.deathPlace].filter(Boolean).join(', ') || (p.deceased ? 'Yes' : ''));
    add('Notes', p.notes);
    d.append(dl);
    for (const w of FT.warnings(tree, p.id, ix)) d.append(el('div', w, 'warn'));
    const bar = el('div', undefined, 'bar');
    const par = ix.parentOf.get(p.id);
    if (!par || par.partners.length < 2) bar.append(button('Add parent', () => openForm('parent', p.id), 'btn primary'));
    bar.append(button('Add partner', () => openForm('partner', p.id), 'btn primary'),
      button('Add child', () => openForm('child', p.id), 'btn primary'),
      button('Add sibling', () => openForm('sibling', p.id), 'btn primary'),
      button('Edit', () => openForm('edit', p.id)),
      button('Delete', async () => {
        if (!await ask({ title: `Delete ${FT.name(p)}?`, text: 'You can undo this until you close the tree.', ok: 'Delete', danger: true })) return;
        change(() => { FT.removePerson(tree, p.id); closeDrawer(); });
      }, 'btn danger'));
    d.append(bar);

    d.append(el('h3', 'Family'));
    const rel = (label, id, union, cut) => {
      const r = el('div', undefined, 'rel');
      r.append(el('span', label), button(FT.name(tree.people[id]), () => view === 'tree' ? pick(id) : goTo(id), 'name'));
      if (union) r.append(button('Unlink', async () => { if (await ask({ title: 'Remove this link?', text: 'Both people stay in the tree.', ok: 'Unlink', danger: true })) change(() => FT.unlink(tree, union, cut)); }, 'cut'));
      d.append(r);
    };
    let any = false;
    if (par) {
      for (const x of par.partners) { rel('Parent', x, par.id, p.id); any = true; }
      for (const x of par.children) if (x !== p.id) { rel('Sibling', x); any = true; }
    }
    for (const u of ix.unions(p.id)) {
      for (const x of u.partners) if (x !== p.id) { rel('Partner', x, u.id, x); any = true; }
      for (const x of u.children) { rel('Child', x, u.id, x); any = true; }
    }
    if (!any) d.append(el('p', 'No relatives linked yet.', 'note'));
  }

  /* ---------- add / edit form ---------- */
  const form = $('personform');
  const TITLES = { solo: 'Add person', parent: 'Add a parent of ', partner: 'Add a partner of ', child: 'Add a child of ', sibling: 'Add a sibling of ', edit: 'Edit ' };
  let existingMap = new Map();

  function openForm(mode, id) {
    adding = { mode, id };
    form.reset();
    const p = tree.people[id];
    $('dlg-title').textContent = TITLES[mode] + (p ? FT.name(p) : '');
    $('dlg-error').textContent = '';
    $('newfields').disabled = false;
    $('existing-row').hidden = mode === 'edit' || mode === 'solo';
    $('again').hidden = !(mode === 'child' || mode === 'sibling');
    $('union-row').hidden = $('share-row').hidden = true;
    if (mode === 'edit') for (const f of FT.FIELDS) { const i = form.elements[f]; if (i.type === 'checkbox') i.checked = !!p[f]; else i.value = p[f] || ''; }
    if (mode === 'child' || mode === 'sibling') {
      const from = mode === 'child' ? p : (ix.parentOf.get(id) || { partners: [] }).partners.map(x => tree.people[x]).find(x => x.sex === 'm') || p;
      form.elements.surname.value = from.sex === 'f' && mode === 'child' ? '' : from.surname || '';
    }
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
    if (!$('existing-row').hidden) {
      const list = $('namelist'); list.textContent = ''; existingMap = new Map();
      for (const x of FT.sorted(tree)) {
        if (x.id === id) continue;
        let label = FT.name(x) + (x.birth ? ' · ' + x.birth : ''), n = 2;
        while (existingMap.has(label)) label = `${FT.name(x)}${x.birth ? ' · ' + x.birth : ''} #${n++}`;
        existingMap.set(label, x.id); list.append(new Option(label));
      }
    }
    if (!$('dlg').open) $('dlg').showModal();
    (mode === 'edit' ? form.elements.given : form.elements.given).focus();
  }
  $('existing').addEventListener('input', () => { $('newfields').disabled = !!$('existing').value.trim(); });
  $('cancel').addEventListener('click', () => $('dlg').close());

  form.addEventListener('submit', e => {
    e.preventDefault();
    const again = e.submitter && e.submitter.value === 'again';
    const { mode, id } = adding, err = $('dlg-error');
    const data = {};
    for (const f of FT.FIELDS) { const i = form.elements[f]; data[f] = i.type === 'checkbox' ? i.checked : i.value.trim(); }
    const typed = $('existing-row').hidden ? '' : $('existing').value.trim();
    if (typed && !existingMap.has(typed)) return void (err.textContent = 'Pick a name from the list, or clear that box to add someone new.');
    if (!typed && !data.given && !data.surname) return void (err.textContent = 'Enter at least a given name or surname.');
    const union = $('union').value || null;
    let newId;
    const problem = change(() => {
      if (mode === 'edit') return void FT.updatePerson(tree, id, data);
      newId = typed ? existingMap.get(typed) : FT.addPerson(tree, data).id;
      if (mode === 'parent') return FT.addParent(tree, id, newId);
      if (mode === 'partner') return FT.addPartner(tree, id, newId, !$('share-row').hidden && $('share').checked ? $('share').dataset.union : null);
      if (mode === 'child') return FT.addChild(tree, id, newId, union);
      if (mode === 'sibling') return FT.addSibling(tree, id, newId);
      tree.focus = newId;
    });
    if (problem) return void (err.textContent = problem);
    if (again) {
      openForm(mode, id);
      if (mode === 'child') $('union').value = union || '';
      toast('Saved. Add the next one.');
      return;
    }
    $('dlg').close();
    if (mode === 'solo') pick(newId);
    if (newId) { const w = FT.warnings(tree, newId, ix); if (w.length) toast(w[0], 6000); }
    if (view === 'tree') TreeView.center($('canvas'));
  });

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
      await PDF.build(tree, meta.name, m => toast(m, 0));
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
    if (view === 'lock' || e.repeat || $('ask').open || $('syncdlg').open) return;
    if ($('dlg').open) { // keep what is typed in the form first
      form.requestSubmit($('save'));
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
