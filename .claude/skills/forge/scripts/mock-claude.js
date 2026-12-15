/*
  Forge QA stand-in for window.claude.use(), to test pages that use the db (or user) capability
  outside Claude. In memory, fresh on every page load.

    node qa.cjs <tool-folder> --init <forge>/scripts/mock-claude.js [--init seed.js]

  Set these before the page runs (in a seed file passed with --init, or a scenario's "init"):
    window.FORGE_MOCK_SEED = {"ideas/a1": {...}, ...}   documents to start with
    window.FORGE_MOCK_OFF  = true                        use() resolves null, as when signed out
    window.FORGE_MOCK_FAIL = "invalid_argument"          every write rejects with this code

  db: doc(), collection(), get/set/update/delete, add, where/orderBy/limit, onSnapshot.
  user: id() "viewer-1", can() true, canEdit() true, isOwner() true. Other names resolve null.
*/
(() => {
  if (window.claude && window.claude.use) return;
  const store = new Map();
  const listeners = new Set();
  const meta = Object.freeze({fromCache: false, hasPendingWrites: false});
  const clone = v => JSON.parse(JSON.stringify(v));
  const segs = p => String(p).split('/').filter(Boolean);
  let seeded = false;
  const seed = () => {
    if (seeded) return;
    seeded = true;
    for (const [p, d] of Object.entries(window.FORGE_MOCK_SEED || {})) store.set(segs(p).join('/'), clone(d));
  };
  const fail = () => window.FORGE_MOCK_FAIL ? Promise.reject({code: window.FORGE_MOCK_FAIL, message: 'mock: ' + window.FORGE_MOCK_FAIL}) : null;
  const snapDoc = (path, d) => Object.freeze({id: segs(path).pop(), exists: d !== undefined, data: () => d === undefined ? undefined : Object.freeze(clone(d)), metadata: meta});
  const notify = () => setTimeout(() => listeners.forEach(fn => fn()), 0);
  const cmp = (a, b) => a < b ? -1 : a > b ? 1 : 0;
  const OPS = {'==': (a, b) => a === b, '!=': (a, b) => a !== b, '<': (a, b) => a < b, '<=': (a, b) => a <= b, '>': (a, b) => a > b, '>=': (a, b) => a >= b,
    'in': (a, b) => b.includes(a), 'not-in': (a, b) => !b.includes(a), 'array-contains': (a, b) => Array.isArray(a) && a.includes(b)};

  function query(cpath, filters = [], order = null, lim = 0) {
    const base = segs(cpath).join('/'), n = segs(cpath).length;
    const run = () => {
      let docs = [...store.entries()]
        .filter(([p]) => { const s = segs(p); return s.length === n + 1 && s.slice(0, n).join('/') === base; })
        .filter(([, d]) => filters.every(([f, op, v]) => OPS[op](d[f], v)))
        .map(([p, d]) => snapDoc(p, d));
      if (order) docs.sort((a, b) => { const x = a.data()[order[0]], y = b.data()[order[0]]; if (x === undefined) return 1; if (y === undefined) return -1; return cmp(x, y) * (order[1] === 'desc' ? -1 : 1); });
      else docs.sort((a, b) => cmp(a.id, b.id));
      if (lim) docs = docs.slice(0, lim);
      return {docs, size: docs.length, empty: !docs.length, docChanges: () => docs.map((doc, i) => ({type: 'added', doc, oldIndex: -1, newIndex: i})), metadata: meta};
    };
    return {
      where: (f, op, v) => query(cpath, [...filters, [f, op, v]], order, lim),
      orderBy: (f, dir = 'asc') => query(cpath, filters, [f, dir], lim),
      limit: k => query(cpath, filters, order, k),
      get: async () => { seed(); return run(); },
      onSnapshot(next) { seed(); const fn = () => next(run()); listeners.add(fn); setTimeout(fn, 20); return () => listeners.delete(fn); }
    };
  }
  let auto = 0;
  const newId = () => 'm' + (++auto).toString(36) + Date.now().toString(36);
  function docRef(path) {
    path = segs(path).join('/');
    if (segs(path).length % 2) throw new TypeError('a document path has an even number of segments: ' + path);
    return {
      id: segs(path).pop(), path,
      get: async () => { seed(); return snapDoc(path, store.get(path)); },
      set: async d => fail() || (store.set(path, clone(d)), notify()),
      update: async d => fail() || (store.has(path) ? (store.set(path, Object.assign(store.get(path), clone(d))), notify()) : Promise.reject({code: 'invalid_argument', message: 'mock: no such document'})),
      delete: async () => fail() || (store.delete(path), notify()),
      onSnapshot(next) { seed(); const fn = () => next(snapDoc(path, store.get(path))); listeners.add(fn); setTimeout(fn, 20); return () => listeners.delete(fn); },
      collection: sub => collRef(path + '/' + sub),
      acquire: async () => ({acquired: true})
    };
  }
  function collRef(path) {
    path = segs(path).join('/');
    if (segs(path).length % 2 === 0) throw new TypeError('a collection path has an odd number of segments: ' + path);
    return Object.assign(query(path), {
      path,
      doc: id => docRef(path + '/' + (id || newId())),
      add: async d => { const f = fail(); if (f) return f; const r = docRef(path + '/' + newId()); await r.set(d); return r; }
    });
  }
  const db = Object.freeze({doc: docRef, collection: collRef});
  const user = Object.freeze({id: async () => 'viewer-1', can: async () => true, canEdit: async () => true, isOwner: async () => true});
  window.claude = {use: async name => {
    if (window.FORGE_MOCK_OFF) return null;
    await new Promise(r => setTimeout(r, 30));
    return name === 'db' ? db : name === 'user' ? user : null;
  }};
})();
