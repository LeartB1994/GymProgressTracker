// Minimal service worker: makes the app installable. It does not cache pages, so private data is never stored offline.
self.addEventListener('install', () => self.skipWaiting());
self.addEventListener('activate', e => e.waitUntil(self.clients.claim()));
self.addEventListener('fetch', () => {});
