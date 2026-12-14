/* Постоянный кэш медиа портфолио: обложки, превью и просмотренные ролики открываются с устройства.
   HTML здесь не кэшируется, поэтому правки сайта видны сразу.
   Если ролик заменили под тем же именем, кэш сам сверится с сервером и обновится. */
const CACHE = 'portfolio-d-media-5';
const MAX_ITEMS = 130;
const CHECK_AFTER = 60 * 60 * 1000;
const MEDIA = /\/Portfolio-D\/video\/(?:[pl]\/)?[\w-]+\.(mp4|webp|jpg)$/;
const LOCAL = /^\/video\/(?:[pl]\/)?[\w-]+\.(mp4|webp|jpg)$/;
const checked = new Map();

self.addEventListener('install', () => self.skipWaiting());
self.addEventListener('activate', e => e.waitUntil((async () => {
  for (const k of await caches.keys()) if (k.startsWith('portfolio-d-media-') && k !== CACHE) await caches.delete(k);
  await self.clients.claim();
})()));

self.addEventListener('fetch', e => {
  const u = new URL(e.request.url);
  if (e.request.method !== 'GET' || u.origin !== location.origin || u.search === '?probe') return;
  if (!MEDIA.test(u.pathname) && !LOCAL.test(u.pathname)) return;
  e.respondWith(media(e, u.origin + u.pathname));
});

async function media(e, key) {
  const req = e.request, range = req.headers.get('range');
  const cache = await caches.open(CACHE);
  const hit = await cache.match(key);
  if (hit) {
    e.waitUntil(refresh(cache, key, hit).catch(() => {}));
    return part(hit, range);
  }
  const light = !/\/video\/(l\/)?[\w-]+\.mp4$/.test(key);
  // большой ролик по кускам отдаём напрямую: пусть играет, не дожидаясь полной загрузки
  if (range && !light) return fetch(req);
  const res = await fetch(key, { signal: req.signal });
  if (res.status !== 200) return res;
  const save = cache.put(key, res.clone()).then(() => trim(cache)).catch(() => {});
  if (!range) { e.waitUntil(save); return res; }
  const out = await part(res, range);
  e.waitUntil(save);
  return out;
}

async function part(res, range) {
  const m = range && /^bytes=(\d+)-(\d*)$/.exec(range);
  if (!m) return res;
  const blob = await res.blob(), from = +m[1], to = m[2] ? Math.min(+m[2], blob.size - 1) : blob.size - 1;
  if (from >= blob.size) return new Response(null, { status: 416, headers: { 'Content-Range': `bytes */${blob.size}` } });
  return new Response(blob.slice(from, to + 1), { status: 206, headers: {
    'Content-Type': res.headers.get('Content-Type') || 'video/mp4', 'Accept-Ranges': 'bytes',
    'Content-Length': String(to - from + 1), 'Content-Range': `bytes ${from}-${to}/${blob.size}` } });
}

async function refresh(cache, key, hit) {
  if (Date.now() - (checked.get(key) || 0) < CHECK_AFTER) return;
  checked.set(key, Date.now());
  const head = await fetch(key, { method: 'HEAD', cache: 'no-cache' });
  if (!head.ok) return;
  const a = head.headers.get('Last-Modified'), b = hit.headers.get('Last-Modified');
  const size = head.headers.get('Content-Length'), was = hit.headers.get('Content-Length');
  // дата меняется при каждой публикации, поэтому решает размер; нет размера — сверяем дату
  if (size && was ? size !== was : a !== b) await cache.delete(key);
}

async function trim(cache) {
  const keys = await cache.keys();
  for (const k of keys.slice(0, Math.max(0, keys.length - MAX_ITEMS))) await cache.delete(k);
}
