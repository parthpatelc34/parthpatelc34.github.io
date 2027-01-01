/* Automatic saving to a private GitHub repository. Only the encrypted backup is sent,
   so GitHub never sees a name. The access token is itself stored encrypted. */
(function () {
  'use strict';
  const FILE = 'familytree.json', API = 'https://api.github.com';
  const SOON = 300; // every change is saved; this only joins writes made at the same moment
  let queue = Promise.resolve(), timer, state = 'off', hooks = { status() {}, canPull: () => true, pulled: async () => {}, photos() {} };

  const fail = (code, message) => Object.assign(new Error(message || code), { code });
  function set(s) { state = s; hooks.status(s); return s; }

  async function api(cfg, path, { method = 'GET', body, raw } = {}) {
    let res;
    try {
      res = await fetch(`${API}/repos/${cfg.repo}${path}`, {
        method, cache: 'no-store', body: body && JSON.stringify(body),
        headers: { Authorization: 'Bearer ' + cfg.token, Accept: raw ? 'application/vnd.github.raw+json' : 'application/vnd.github+json', 'X-GitHub-Api-Version': '2022-11-28' }
      });
    } catch (e) { throw fail('offline'); }
    if (res.status === 404) return null;
    if (res.status === 401) throw fail('token');
    if (res.status === 409 || res.status === 422) throw fail('conflict');
    if (res.status === 403 || res.status === 429) {
      const slow = res.status === 429 || res.headers.get('retry-after') || res.headers.get('x-ratelimit-remaining') === '0' ||
        /rate limit/i.test((await res.json().catch(() => ({}))).message || '');
      throw fail(slow ? 'busy' : 'token');
    }
    if (!res.ok) throw fail('error', 'GitHub answered ' + res.status);
    return raw ? res.text() : res.json();
  }

  async function check(cfg) {
    if (!/^[\w.-]+\/[\w.-]+$/.test(cfg.repo)) throw fail('repo');
    const r = await api(cfg, '');
    if (!r) throw fail('repo');
    if (!r.private) throw fail('public'); // never send family data to a public repository
  }
  const remote = async cfg => { const f = await api(cfg, '/contents/' + FILE); return f && f.sha; };
  const download = async (cfg, sha) => { const t = await api(cfg, '/git/blobs/' + sha, { raw: true }); if (!t) throw fail('error'); return t; };

  async function push(cfg, sha) {
    const { text, rev } = await Store.snapshot();
    cfg = await sendPhotos({ ...cfg });
    const res = await api(cfg, '/contents/' + FILE, { method: 'PUT', body: { message: 'Update family trees', content: btoa(text), sha: sha || undefined } });
    if (!res) throw fail('token'); // GitHub answers 404 when the token may not write
    await Store.setSync({ ...cfg, sha: res.content.sha, syncedRev: rev, replaced: [sha, ...(cfg.replaced || [])].filter(Boolean).slice(0, 10), at: Date.now() });
    return (await Store.rev()) === rev ? 'saved' : 'pending';
  }

  async function pull(cfg, sha, rev) {
    if (!hooks.canPull()) return 'behind';
    await Store.restore(await download(cfg, sha), null, { expectRev: rev, sync: { ...cfg, sha } });
    photosChecked = false;
    await fetchPhotos(cfg);
    await hooks.pulled();
    return 'saved';
  }

  const photoPath = id => `/contents/photos/${Store.tag()}/${id}.json`;

  /* Each photo is its own file, uploaded once, before the tree that refers to it. */
  async function sendPhotos(cfg) {
    const sent = new Set(cfg.photos || []);
    for (const id of await Store.photoIds()) {
      const path = photoPath(id);
      if (sent.has(path)) continue;
      const box = await Store.photoBox(id);
      if (!box) continue;
      try {
        if (!await api(cfg, path, { method: 'PUT', body: { message: 'Add a photo', content: btoa(JSON.stringify(box)) } })) throw fail('token');
      } catch (e) {
        if (e.code !== 'conflict' || !await api(cfg, path)) throw e; // already there
      }
      sent.add(path);
      cfg.photos = [...sent];
      await Store.setSync(cfg); // an interrupted save does not start over
    }
    return cfg;
  }

  let photosChecked = false;
  async function fetchPhotos(cfg) {
    for (const id of await Store.photoIds()) {
      if (await Store.photoBox(id)) continue;
      const text = await api(cfg, photoPath(id), { raw: true });
      if (text) await Store.putPhotoBox(id, JSON.parse(text));
    }
    photosChecked = true;
  }

  /* prefer: 'local' or 'remote' settles a conflict; otherwise whichever side changed wins,
     and if both changed nothing is touched. */
  async function once(prefer) {
    const cfg = await Store.getSync();
    if (!cfg) return 'off';
    set('saving');
    await check(cfg);
    const rev = await Store.rev(), dirty = rev !== cfg.syncedRev;
    let sha = await remote(cfg);
    // just after a save GitHub can still answer with the version we replaced
    if (Date.now() - (cfg.at || 0) < 60000 && (cfg.replaced || []).includes(sha)) sha = cfg.sha;
    const moved = !!sha && sha !== cfg.sha;
    if (prefer === 'local') return push(cfg, sha);
    if (prefer === 'remote') return sha ? pull(cfg, sha, rev) : push(cfg, sha);
    if (moved && dirty) return 'conflict';
    if (moved) return pull(cfg, sha, rev);
    if (dirty || !sha) return push(cfg, sha);
    if (!photosChecked) { await fetchPhotos(cfg); hooks.photos(); }
    return 'saved';
  }

  function run(prefer) {
    clearTimeout(timer);
    return queue = queue.catch(() => {}).then(async () => {
      let s;
      try { s = await once(prefer); }
      catch (e) {
        s = ['offline', 'token', 'repo', 'public', 'conflict', 'busy', 'passphrase', 'changed'].includes(e.code) ? e.code : 'error';
        if (s === 'error') console.warn(e);
      }
      set(s);
      if (s === 'pending' || s === 'changed' || s === 'behind') later();
      else if (s === 'offline' || s === 'busy') timer = setTimeout(run, 60000);
      return s;
    });
  }

  function later() {
    if (state === 'off' || state === 'conflict') return;
    clearTimeout(timer);
    timer = setTimeout(run, SOON); // a change made during a save is sent right after it
  }

  window.Sync = {
    init(h) { hooks = h; Store.onChange(() => { if (state !== 'off') { if (state !== 'conflict') set('pending'); later(); } }); },
    get state() { return state; },
    run,
    async start() { set((await Store.getSync()) ? 'pending' : 'off'); if (state !== 'off') await run(); },

    /* Turn on saving for data already in this browser. */
    async connect(repo, token) {
      const cfg = { repo, token };
      await check(cfg);
      const empty = !(await Store.trees()).length;
      photosChecked = false;
      await Store.setSync({ ...cfg, sha: null, syncedRev: empty ? await Store.rev() : -1 });
      set('pending');
      return run();
    },

    /* A new browser: fetch the saved trees and open them with their passphrase. */
    async load(repo, token, pass) {
      const cfg = { repo, token };
      await check(cfg);
      const sha = await remote(cfg);
      if (!sha) throw fail('nothing');
      await Store.restore(await download(cfg, sha), pass, { sync: { ...cfg, sha } });
      photosChecked = false; // the first save check fetches them
    },

    disconnect() {
      clearTimeout(timer);
      return queue = queue.catch(() => {}).then(async () => { await Store.setSync(null); set('off'); });
    },

    /* Save anything outstanding, without keeping the user waiting for long. */
    async flush() {
      await Store.flush();
      const cfg = await Store.getSync();
      if (!cfg || state === 'conflict' || (await Store.rev()) === cfg.syncedRev) return true;
      const s = await Promise.race([run(), new Promise(r => setTimeout(() => r('slow'), 8000))]);
      return s === 'saved';
    }
  };

  addEventListener('online', () => { if (state === 'offline') run(); });
  document.addEventListener('visibilitychange', () => {
    // leaving: save now. returning: pick up changes made on another device
    if (!['off', 'conflict', 'saving'].includes(state)) run();
  });
})();
