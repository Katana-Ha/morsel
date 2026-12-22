// Keeps the app's own files on the device so it opens without waiting for the network.
// The saved copy is used at once and refreshed in the background; a new version shows on the next open.
const CACHE = 'morsel-1';
const BASE = new URL('./', self.location).href;
const SHELL = ['./', 'db.js', 'firebase-config.js', 'manifest.webmanifest', 'icons/icon-192.png'].map(p => new URL(p, BASE).href);
// Must match FB in db.js. These files never change for a given version.
const FB = 'https://www.gstatic.com/firebasejs/10.12.2/';
const SDK = ['firebase-app.js', 'firebase-auth.js', 'firebase-firestore.js'].map(f => FB + f);
const DATA = ['foods.json', 'dishes.json', 'nzfoods.json'].map(p => new URL(p, BASE).href);

self.addEventListener('install', e => e.waitUntil((async () => {
  const c = await caches.open(CACHE);
  await Promise.all([c.addAll(SHELL.map(u => new Request(u, { cache: 'no-cache' }))), c.addAll(SDK)]);
  await self.skipWaiting();
})()));

self.addEventListener('activate', e => e.waitUntil((async () => {
  // other apps can share this origin, so only remove this app's old caches
  for (const k of await caches.keys()) if (k.startsWith('morsel-') && k !== CACHE) await caches.delete(k);
  await self.clients.claim();
})()));

// Fetch the app files together and swap them in only if every one arrived, so versions never mix
async function refreshShell() {
  const c = await caches.open(CACHE);
  const rs = await Promise.all(SHELL.map(u => fetch(u, { cache: 'no-cache' })));
  if (rs.some(r => !r.ok)) return;
  let changed = false;
  for (let i = 0; i < 3; i++) {
    const old = await c.match(SHELL[i]);
    if (old && await old.text() !== await rs[i].clone().text()) changed = true;
  }
  await Promise.all(SHELL.map((u, i) => c.put(u, rs[i])));
  if (changed) for (const w of await self.clients.matchAll({ type: 'window' })) w.postMessage('morsel-new');
}

async function cacheFirst(req, key, refresh, e) {
  const c = await caches.open(CACHE), hit = await c.match(key);
  const get = async opt => { const r = await fetch(req, opt); if (r.ok) await c.put(key, r.clone()); return r; };
  if (!hit) return get();
  if (refresh) e.waitUntil(get({ cache: 'no-cache' }).catch(() => {}));
  return hit;
}

self.addEventListener('fetch', e => {
  const r = e.request;
  if (r.method !== 'GET') return;
  const u = new URL(r.url), key = u.origin + u.pathname;
  if (r.mode === 'navigate') {
    if (key !== BASE && key !== BASE + 'index.html') return;
    e.respondWith(caches.open(CACHE).then(c => c.match(BASE)).then(hit => hit || fetch(r)));
    // wait until this page has its files, or it could get an old page with a new db.js
    e.waitUntil(new Promise(ok => setTimeout(ok, 4000)).then(refreshShell).catch(() => {}));
  } else if (SHELL.includes(key)) e.respondWith(cacheFirst(r, key, false, e));
  else if (SDK.includes(key)) e.respondWith(cacheFirst(r, key, false, e));
  else if (DATA.includes(key)) e.respondWith(cacheFirst(r, key, true, e));
});
