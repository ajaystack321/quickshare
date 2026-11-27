const CACHE_NAME = "quickshare-v1";
const APP_FILES = ["/", "/static/css/style.css", "/static/js/app.js", "/static/manifest.json"];

self.addEventListener("install", event => {
    event.waitUntil(caches.open(CACHE_NAME).then(cache => cache.addAll(APP_FILES)));
    self.skipWaiting();
});

self.addEventListener("activate", event => {
    event.waitUntil(caches.keys().then(keys => Promise.all(
        keys.filter(key => key !== CACHE_NAME).map(key => caches.delete(key))
    )));
    self.clients.claim();
});

self.addEventListener("fetch", event => {
    const request = event.request;
    const url = new URL(request.url);

    if (request.method !== "GET" || url.origin !== self.location.origin) return;

    if (url.pathname.startsWith("/upload") ||
        url.pathname.startsWith("/download/") ||
        url.pathname === "/qr.png" ||
        url.pathname.startsWith("/api/")) return;

    if (request.mode === "navigate") {
        event.respondWith(fetch(request).catch(() => caches.match("/")));
        return;
    }

    event.respondWith(caches.match(request).then(cached => cached || fetch(request)));
});
