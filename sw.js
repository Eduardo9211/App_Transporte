const CACHE_NAME = 'transporte-v32';
const urlsToCache = [
  './',
  './index.html',
  './manifest.json'
];

self.addEventListener('install', event => {
  event.waitUntil(
    caches.open(CACHE_NAME).then(cache => {
      return cache.addAll(urlsToCache);
    }).then(() => self.skipWaiting())
  );
});

self.addEventListener('activate', event => {
  event.waitUntil(
    caches.keys().then(cacheNames => {
      return Promise.all(
        cacheNames.map(cacheName => {
          if (cacheName !== CACHE_NAME) {
            return caches.delete(cacheName);
          }
        })
      );
    }).then(() => self.clients.claim())
  );
});

self.addEventListener('fetch', event => {
  if (event.request.method !== 'GET') return;

  if (event.request.mode === 'navigate') {
    event.respondWith(
      fetch(event.request)
        .then(fetchResponse => {
          const copia = fetchResponse.clone();
          caches.open(CACHE_NAME).then(cache => cache.put('./index.html', copia));
          return fetchResponse;
        })
        .catch(() => caches.match('./index.html'))
    );
    return;
  }

  event.respondWith(
    caches.match(event.request).then(cachedResponse => {
      if (cachedResponse) return cachedResponse;

      return fetch(event.request).then(fetchResponse => {
        if (fetchResponse && fetchResponse.status === 200) {
          const copia = fetchResponse.clone();
          caches.open(CACHE_NAME).then(cache => cache.put(event.request, copia));
        }
        return fetchResponse;
      }).catch(() => cachedResponse);
    })
  );
});