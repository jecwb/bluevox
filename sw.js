const VERSION = 'bluevox-v2.1';
const SHELL = ['./', 'index.html', 'manifest.json', 'icon-192.png', 'icon-512.png', 'repertorio.xml'];

self.addEventListener('install', e => {
  e.waitUntil(caches.open(VERSION).then(c => c.addAll(SHELL)).then(() => self.skipWaiting()));
});

self.addEventListener('activate', e => {
  e.waitUntil(
    caches.keys()
      .then(keys => Promise.all(keys.filter(k => k !== VERSION).map(k => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

// Áudio (VS): cache-first, com suporte a Range (necessário para tocar/seek offline)
async function audio(req) {
  const cache = await caches.open(VERSION);
  let res = await cache.match(req.url);
  if (!res) {
    const net = await fetch(req.url);
    if (net.ok) cache.put(req.url, net.clone());
    res = net;
  }
  const range = req.headers.get('range');
  if (!range || res.status === 206) return res;
  const buf = await res.arrayBuffer();
  const [, a, b] = /bytes=(\d*)-(\d*)/.exec(range);
  const start = a ? +a : 0, end = b ? +b : buf.byteLength - 1;
  return new Response(buf.slice(start, end + 1), {
    status: 206,
    headers: {
      'Content-Type': res.headers.get('Content-Type') || 'audio/mpeg',
      'Content-Range': `bytes ${start}-${end}/${buf.byteLength}`,
      'Content-Length': end - start + 1
    }
  });
}

// Demais arquivos: rede primeiro (sempre pega a versão nova), cache como reserva offline
self.addEventListener('fetch', e => {
  const req = e.request;
  if (req.method !== 'GET' || new URL(req.url).origin !== location.origin) return;
  if (/\.mp3$/i.test(req.url)) return e.respondWith(audio(req));
  e.respondWith(
    fetch(req)
      .then(res => { const copy = res.clone(); caches.open(VERSION).then(c => c.put(req, copy)); return res; })
      .catch(() => caches.match(req).then(r => r || caches.match('index.html')))
  );
});
