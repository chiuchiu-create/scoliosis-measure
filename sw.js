// 網頁本體：先抓網路上的最新版（不用瀏覽器快取），沒網路時才用離線快取
// 圖示、字型等：先用快取，背景更新
const CACHE = 'cobb-v43';
const CORE = ['./', './index.html', './manifest.webmanifest', './icons/icon-192.png', './icons/icon-512.png', './icons/apple-touch-icon.png'];
self.addEventListener('install', e => {
  e.waitUntil(caches.open(CACHE).then(c => c.addAll(CORE.map(u => new Request(u, {cache: 'reload'})))).then(() => self.skipWaiting()));
});
self.addEventListener('activate', e => {
  e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== CACHE).map(k => caches.delete(k)))).then(() => self.clients.claim()));
});
self.addEventListener('fetch', e => {
  const r = e.request;
  if (r.method !== 'GET') return;
  const u = new URL(r.url), base = new URL(self.registration.scope).pathname;
  if (u.origin === location.origin && u.pathname.startsWith(base + 'beta/')) return; // 測試版不經過快取
  const page = u.pathname === base || u.pathname === base + 'index.html';
  if (page) {
    e.respondWith(fetch(r, {cache: 'no-cache'}).then(res => {
      if (res.ok) caches.open(CACHE).then(c => c.put('./index.html', res.clone()));
      return res;
    }).catch(() => caches.match('./index.html')));
    return;
  }
  e.respondWith(caches.open(CACHE).then(async c => {
    const hit = await c.match(r);
    const net = fetch(r).then(res => { if (res.ok || res.type === 'opaque') c.put(r, res.clone()); return res; }).catch(() => hit);
    return hit || net;
  }));
});
