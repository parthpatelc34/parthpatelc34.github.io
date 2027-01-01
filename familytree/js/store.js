/* Encrypted storage. Everything written to IndexedDB or a backup file is AES-GCM
   encrypted with a key derived from the passphrase. Encryption at rest matters:
   every project on parthpatelc34.github.io shares one browser storage origin. */
(function () {
  'use strict';
  const ITER = 600000;
  const enc = new TextEncoder(), dec = new TextDecoder();
  let db, key, salt, chain = Promise.resolve(), changed = () => {};

  const b64 = buf => { const a = new Uint8Array(buf); let s = ''; for (let i = 0; i < a.length; i += 32768) s += String.fromCharCode.apply(null, a.subarray(i, i + 32768)); return btoa(s); };
  const unb64 = s => Uint8Array.from(atob(s), c => c.charCodeAt(0));

  const open = () => db ? Promise.resolve(db) : new Promise((res, rej) => {
    const r = indexedDB.open('familytree', 1);
    r.onupgradeneeded = () => r.result.createObjectStore('kv');
    r.onsuccess = () => res(db = r.result);
    r.onerror = () => rej(r.error);
  });
  const run = async (mode, fn) => {
    await open();
    return new Promise((res, rej) => {
      const tx = db.transaction('kv', mode), req = fn(tx.objectStore('kv'));
      tx.oncomplete = () => res(req && req.result);
      tx.onerror = tx.onabort = () => rej(tx.error);
    });
  };
  const get = k => run('readonly', s => s.get(k));
  /* 'rev' counts local changes, so saving to GitHub knows whether anything is new. */
  const bump = s => { s.get('rev').onsuccess = e => s.put((e.target.result || 0) + 1, 'rev'); };
  const queued = fn => chain = chain.catch(() => {}).then(fn);
  const keys = () => run('readonly', s => s.getAllKeys());

  async function derive(pass, s) {
    const base = await crypto.subtle.importKey('raw', enc.encode(pass.normalize('NFC')), 'PBKDF2', false, ['deriveKey']);
    return crypto.subtle.deriveKey({ name: 'PBKDF2', salt: s, iterations: ITER, hash: 'SHA-256' }, base,
      { name: 'AES-GCM', length: 256 }, false, ['encrypt', 'decrypt']);
  }
  async function seal(obj, k = key) {
    const iv = crypto.getRandomValues(new Uint8Array(12));
    const data = await crypto.subtle.encrypt({ name: 'AES-GCM', iv }, k, enc.encode(JSON.stringify(obj)));
    return { iv: b64(iv), data: b64(data) };
  }
  const unseal = async (box, k = key) => JSON.parse(dec.decode(
    await crypto.subtle.decrypt({ name: 'AES-GCM', iv: unb64(box.iv) }, k, unb64(box.data))));

  window.Store = {
    exists: async () => !!(await get('meta')),

    async create(pass) {
      salt = crypto.getRandomValues(new Uint8Array(16));
      key = await derive(pass, salt);
      const index = await seal({ trees: [] });
      await run('readwrite', s => { s.put({ salt: b64(salt) }, 'meta'); s.put(index, 'index'); });
      if (navigator.storage && navigator.storage.persist) navigator.storage.persist();
    },

    async unlock(pass) {
      const meta = await get('meta');
      const s = unb64(meta.salt), k = await derive(pass, s);
      await unseal(await get('index'), k); // throws on a wrong passphrase
      salt = s; key = k;
    },

    flush: () => chain.catch(() => {}), // wait for pending saves

    async trees() { return (await unseal(await get('index'))).trees; },
    async load(id) { return unseal(await get('tree:' + id)); },

    onChange(fn) { changed = fn; },
    rev: async () => (await get('rev')) || 0,
    async getSync() { const box = key && await get('sync'); return box ? unseal(box) : null; },
    async setSync(cfg) {
      const box = cfg && await seal(cfg);
      await run('readwrite', s => cfg ? s.put(box, 'sync') : s.delete('sync'));
    },

    /* Writes are queued so a slow older save can never overwrite a newer one. */
    write(trees, id, tree) {
      const snapshot = JSON.parse(JSON.stringify({ trees, tree: tree || null }));
      return queued(async () => {
        const index = await seal({ trees: snapshot.trees });
        const body = snapshot.tree && await seal(snapshot.tree);
        await run('readwrite', s => {
          s.put(index, 'index');
          if (body) s.put(body, 'tree:' + id);
          bump(s);
        });
        changed();
      });
    },
    remove(trees, id) {
      return queued(async () => {
        const index = await seal({ trees });
        await run('readwrite', s => { s.put(index, 'index'); s.delete('tree:' + id); bump(s); });
        changed();
      });
    },

    /* Photos are stored one to a record and never change, so saving stays quick. */
    async putPhoto(id, url) {
      const box = await seal(url);
      await run('readwrite', s => s.put(box, 'photo:' + id));
    },
    async photo(id) { const box = await get('photo:' + id); return box ? unseal(box) : null; },
    photoBox: id => get('photo:' + id),
    async putPhotoBox(id, box) {
      await unseal(box); // refuse anything this passphrase cannot open
      await run('readwrite', s => s.put(box, 'photo:' + id));
    },
    /* Every photo some person in some tree refers to. */
    async photoIds() {
      const ids = new Set();
      for (const t of await this.trees()) for (const p of Object.values((await this.load(t.id)).people)) if (p.photo) ids.add(p.photo);
      return [...ids];
    },
    /* Names a folder for photos: they are tied to the passphrase they were encrypted with. */
    tag: () => Array.from(salt.slice(0, 8), b => b.toString(16).padStart(2, '0')).join(''),

    /* A file for someone else: its own passphrase, nothing stored here. */
    async sealShare(pass, data) {
      const s = crypto.getRandomValues(new Uint8Array(16));
      const box = await seal(data, await derive(pass, s));
      return JSON.stringify({ app: 'familytree-share', v: 1, salt: b64(s), box });
    },
    async openShare(pass, text) {
      const f = JSON.parse(text);
      if (f.app !== 'familytree-share') throw Object.assign(new Error('not a shared file'), { code: 'format' });
      return unseal(f.box, await derive(pass, unb64(f.salt)));
    },

    /* The encrypted contents of this browser, and the change count they correspond to. */
    snapshot() {
      return queued(async () => {
        const out = { app: 'familytree', v: 1, meta: await get('meta'), index: await get('index'), trees: {} };
        for (const t of await this.trees()) out.trees[t.id] = await get('tree:' + t.id);
        return { text: JSON.stringify(out), rev: await this.rev() };
      });
    },
    async backup() {
      const out = JSON.parse((await this.snapshot()).text);
      out.photos = {};
      for (const id of await this.photoIds()) { const box = await get('photo:' + id); if (box) out.photos[id] = box; }
      return JSON.stringify(out);
    },

    /* Replaces everything here. The file is decrypted in full before anything is touched.
       Without a passphrase the current key is used (same data, saved by another device).
       opts.expectRev: refuse if there were edits meanwhile. opts.sync: GitHub settings to keep. */
    restore(text, pass, opts = {}) {
      return queued(async () => {
        const f = JSON.parse(text);
        if (f.app !== 'familytree') throw new Error('not a family tree backup');
        const s = unb64(f.meta.salt);
        if (!pass && f.meta.salt !== b64(salt)) throw Object.assign(new Error('different passphrase'), { code: 'passphrase' });
        const k = pass ? await derive(pass, s) : key;
        for (const t of (await unseal(f.index, k)).trees) await unseal(f.trees[t.id], k);
        const rev = await this.rev();
        if (opts.expectRev !== undefined && rev !== opts.expectRev) throw Object.assign(new Error('edited meanwhile'), { code: 'changed' });
        const sync = opts.sync && await seal({ ...opts.sync, syncedRev: rev + 1 }, k);
        // photos already here stay, unless they were encrypted with another passphrase
        const samekey = salt && f.meta.salt === b64(salt);
        const drop = (await keys()).filter(x => !samekey || !x.startsWith('photo:'));
        await run('readwrite', st => {
          for (const x of drop) st.delete(x);
          for (const [id, box] of Object.entries(f.photos || {})) st.put(box, 'photo:' + id);
          st.put(f.meta, 'meta'); st.put(f.index, 'index'); st.put(rev + 1, 'rev');
          if (sync) st.put(sync, 'sync');
          for (const [id, box] of Object.entries(f.trees)) st.put(box, 'tree:' + id);
        });
        salt = s; key = k;
      });
    }
  };
})();
