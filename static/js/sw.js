/* 2048 Pro Service Worker - PWA Offline Support */
const CACHE_NAME = '2048pro-v1';
const STATIC_ASSETS = [
  '/',
  '/game/',
  '/static/css/main.css',
  '/static/css/game.css',
  '/static/js/game.js',
  '/static/js/base.js',
  '/static/manifest.json',
];

self.addEventListener('install', event => {
  event.waitUntil(
    caches.open(CACHE_NAME).then(cache => cache.addAll(STATIC_ASSETS))
  );
  self.skipWaiting();
});

self.addEventListener('activate', event => {
  event.waitUntil(
    caches.keys().then(keys =>
      Promise.all(keys.filter(k => k !== CACHE_NAME).map(k => caches.delete(k)))
    )
  );
  self.clients.claim();
});

self.addEventListener('fetch', event => {
  const { request } = event;
  // Network-first for API calls
  if (request.url.includes('/api/') || request.url.includes('/game/save') || request.url.includes('/game/submit')) {
    event.respondWith(
      fetch(request).catch(() => new Response('{"error":"offline"}', { headers: { 'Content-Type': 'application/json' } }))
    );
    return;
  }
  // Cache-first for static assets
  event.respondWith(
    caches.match(request).then(cached => cached || fetch(request).then(res => {
      if (res.ok && request.method === 'GET') {
        const clone = res.clone();
        caches.open(CACHE_NAME).then(c => c.put(request, clone));
      }
      return res;
    }))
  );
});

// Background sync for score submission
self.addEventListener('sync', event => {
  if (event.tag === 'submit-score') {
    event.waitUntil(syncPendingScores());
  }
});

async function syncPendingScores() {
  const pending = await getFromIDB('pending_scores');
  if (!pending) return;
  try {
    await fetch('/game/submit/', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(pending)
    });
    await deleteFromIDB('pending_scores');
  } catch (e) {}
}

function getFromIDB(key) { return Promise.resolve(null); }
function deleteFromIDB(key) { return Promise.resolve(); }
