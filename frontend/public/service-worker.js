const CACHE = 'fsi-shell-v2';
const API_CACHE = 'fsi-api-v1';
const SHELL = ['/', '/dashboard', '/offline', '/manifest.json'];
self.addEventListener('install', (event) => { event.waitUntil(caches.open(CACHE).then((c) => c.addAll(SHELL))); self.skipWaiting(); });
self.addEventListener('activate', (event) => { event.waitUntil(caches.keys().then((keys) => Promise.all(keys.filter((k) => ![CACHE, API_CACHE].includes(k)).map((k) => caches.delete(k))))); self.clients.claim(); });
async function staleWhileRevalidate(req) { const cache = await caches.open(API_CACHE); const cached = await cache.match(req); const network = fetch(req).then((res) => { if (res.ok) cache.put(req, res.clone()); return res; }).catch(() => cached); return cached || network; }
async function networkFirst(req) { const cache = await caches.open(CACHE); try { const res = await fetch(req); if (req.method === 'GET' && res.ok) cache.put(req, res.clone()); return res; } catch { return (await cache.match(req)) || (await cache.match('/offline')); } }
self.addEventListener('fetch', (event) => { const req = event.request; const url = new URL(req.url); if (url.pathname.startsWith('/api/claims') && req.method === 'GET') { event.respondWith(staleWhileRevalidate(req)); return; } if (url.pathname.startsWith('/api/') && req.method !== 'GET') { event.respondWith(fetch(req)); return; } if (req.mode === 'navigate') { event.respondWith(networkFirst(req)); return; } if (req.method === 'GET') event.respondWith(caches.match(req).then((cached) => cached || fetch(req))); });
